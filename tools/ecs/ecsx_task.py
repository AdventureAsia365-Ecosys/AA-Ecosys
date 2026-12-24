#!/usr/bin/env python3
"""Task mode of tools/ecs/ecsx.sh (AA-1440): run a script as a one-off ECS task instead of ECS exec into a service.

The CRM services have ECS exec off (AA-CIS-Infra, variable per service). The agent's read-only CRM checks (the tour-sync
CRM check, tools/db/q.sh crm, data checks) run here instead, in a one-off task of the family aa-crm-dev-ops-read
(AA-CIS-Infra modules/environment/crm_ops_read.tf). That family uses the same image as the API, has NO task role (no AWS
credentials in the container) and gets only DATABASE_URL injected. The runner (ecsx_task_runner.py) opens every session
read-only.

    ecsx.sh picks this mode for aa-crm-dev-api; it calls: ecsx_task.py --service S --id RUN_ID SCRIPT [VAR=value ...]

Steps: check the family (exists, no task role, not the never-pushed bootstrap image) -> put the script and the runner on
the bronze bucket (scripts/ecsx/) and presign them (10 min) -> run-task in the service's own subnets and security group
(read from the service, never written in this repo) -> wait for STOPPED -> read the task log stream -> print the output,
keep it in .tmp-session/ecsx/<run id>.out (ECSX_OUT_DIR) -> remove the S3 objects -> exit with the script's code.

Exit codes: the script's own | 2 refused before anything ran | 3 no STOPPED within ECSX_TIMEOUT (the task may still be
running: its id is printed; it stops by itself at ECSX_SCRIPT_TIMEOUT) | 4 the task stopped without a container exit code
(it never started: the stopped reason is printed) | 5 rc 0 and no output at all (ECSX_ALLOW_EMPTY=1 when expected).
Orchestrator only (the subagent hook blocks ecsx.sh). Runbook: docs/ops/runbooks/ecs-exec-s3-mediated.md (task mode).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGION = "us-west-1"
CLUSTER = "aa-cis-dev-cluster"
# The services that have a one-off read family. Every other service has none: a check there needs the break-glass
# window (docs/ops/runbooks/crm-exec-break-glass.md) or an app route.
FAMILY_OF = {"aa-crm-dev-api": "aa-crm-dev-ops-read"}
MARKER = "ECSX_TASK_"
PRESIGN_S = 600
# The task's own variables: a VAR=value pair may not replace them.
RESERVED = {"DATABASE_URL", "PYTHONPATH", "ECSX_SCRIPT_URL", "ECSX_SCRIPT_SHA", "ECSX_RUNNER_URL", "ECSX_RUNNER_SHA",
            "ECSX_APP_DIR", "ECSX_TMP_DIR"}
PAIR = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=[A-Za-z0-9_.:,/@+-]*$")


class Refused(Exception):
    pass


def log(msg: str) -> None:
    print(f"ecsx: {msg}", file=sys.stderr, flush=True)


def env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


# ---------------------------------------------------------------- pure helpers (unit-tested in test_ecsx_task.py)

def family_for(service: str) -> str:
    if service not in FAMILY_OF:
        raise Refused(f"{service} has no one-off read task: CRM web checks need the break-glass window "
                      "(docs/ops/runbooks/crm-exec-break-glass.md); other services keep ECSX_MODE s3 / local")
    return os.environ.get("ECSX_TASK_FAMILY") or FAMILY_OF[service]


def pairs_env(pairs: list[str]) -> list[dict[str, str]]:
    out = []
    for kv in pairs:
        if not PAIR.match(kv):
            raise Refused(f"bad VAR=value: {kv}")
        name, _, value = kv.partition("=")
        if name in RESERVED:
            raise Refused(f"{name} is set by the task itself and cannot be a VAR=value pair")
        out.append({"name": name, "value": value})
    return out


def check_family(td: dict) -> tuple[str, str, str]:
    """(container name, log group, stream prefix) of a usable one-off family; Refused otherwise."""
    if td.get("taskRoleArn"):
        raise Refused(f"{td.get('family')} has a task role: the one-off read task must run without AWS credentials")
    containers = td.get("containerDefinitions") or []
    if len(containers) != 1:
        raise Refused(f"{td.get('family')}: expected exactly one container")
    c = containers[0]
    if str(c.get("image", "")).endswith(":bootstrap"):
        raise Refused(f"{td.get('family')} still names the bootstrap image: deploy the CRM API once (its deploy "
                      "registers the one-off revision with the image it rolls out)")
    opts = (c.get("logConfiguration") or {}).get("options") or {}
    if not opts.get("awslogs-group") or not opts.get("awslogs-stream-prefix"):
        raise Refused(f"{td.get('family')}: the container has no awslogs group / stream prefix")
    return c["name"], opts["awslogs-group"], opts["awslogs-stream-prefix"]


def boot_command() -> list[str]:
    """The container command: fetch the runner, check its sha256, run it (no shell, no file, no curl in the image)."""
    code = ("import hashlib,os,urllib.request as u;"
            "b=u.urlopen(os.environ['ECSX_RUNNER_URL'],timeout=30).read();"
            "assert hashlib.sha256(b).hexdigest()==os.environ['ECSX_RUNNER_SHA'],'runner sha256';"
            "exec(compile(b,'ecsx_task_runner.py','exec'))")
    return ["python", "-c", code]


def overrides(container: str, script_url: str, script_sha: str, runner_url: str, runner_sha: str,
              extra: list[dict[str, str]]) -> dict:
    env = [{"name": "ECSX_SCRIPT_URL", "value": script_url}, {"name": "ECSX_SCRIPT_SHA", "value": script_sha},
           {"name": "ECSX_RUNNER_URL", "value": runner_url}, {"name": "ECSX_RUNNER_SHA", "value": runner_sha},
           {"name": "PYTHONUNBUFFERED", "value": "1"}, *extra]
    return {"containerOverrides": [{"name": container, "command": boot_command(), "environment": env}]}


def stream_name(prefix: str, container: str, task_arn: str) -> str:
    return f"{prefix}/{container}/{task_arn.rsplit('/', 1)[-1]}"


def split_output(messages: list[str]) -> tuple[str, int | None, bool]:
    """(the script's output without the runner's markers, the RC marker's value or None, saw the end marker)."""
    kept, rc = [], None
    for m in messages:
        if m.startswith(MARKER):
            if m.startswith(MARKER + "RC="):
                rc = int(m[len(MARKER) + 3:].strip() or 1)
            elif m.startswith(MARKER + "ERROR"):
                kept.append(m)
            continue
        kept.append(m)
    text = "\n".join(kept)
    return (text + "\n" if kept else ""), rc, rc is not None


def out_file(run_id: str) -> Path:
    d = Path(os.environ.get("ECSX_OUT_DIR") or HERE.parents[1] / ".tmp-session" / "ecsx")
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{run_id}.out"


# ---------------------------------------------------------------- AWS calls (the aws CLI, one line each)

class Aws:
    def __init__(self, profile: str):
        self.profile = profile

    def run(self, *args: str, timeout: int = 120) -> str:
        p = subprocess.run(["aws", *args, "--profile", self.profile, "--region", REGION], capture_output=True,
                           text=True, timeout=timeout)
        if p.returncode != 0:
            raise RuntimeError(f"aws {' '.join(args[:2])} failed: {p.stderr.strip()[:300]}")
        return p.stdout

    def json(self, *args: str) -> dict:
        return json.loads(self.run(*args, "--output", "json") or "{}")


def log_messages(aws: Aws, group: str, stream: str) -> list[str]:
    msgs, token = [], None
    while True:
        args = ["logs", "get-log-events", "--log-group-name", group, "--log-stream-name", stream, "--start-from-head"]
        if token:
            args += ["--next-token", token]
        try:
            page = aws.json(*args)
        except RuntimeError as e:
            if "ResourceNotFoundException" in str(e):
                return msgs  # the stream does not exist yet (or the task never started)
            raise
        msgs += [e.get("message", "") for e in page.get("events", [])]
        nxt = page.get("nextForwardToken")
        if not nxt or nxt == token:
            return msgs
        token = nxt


def run(service: str, run_id: str, script: Path, pairs: list[str]) -> int:
    aws = Aws(os.environ.get("ECSX_PROFILE") or os.environ.get("AA_AWS_PROFILE") or "aa365-sso")
    bucket = os.environ.get("ECSX_BUCKET", "aa-cis-bronze-005097885195")
    family = family_for(service)
    extra = pairs_env(pairs)
    td = aws.json("ecs", "describe-task-definition", "--task-definition", family).get("taskDefinition") or {}
    container, group, prefix = check_family(td)
    svc = (aws.json("ecs", "describe-services", "--cluster", CLUSTER, "--services", service).get("services") or [{}])[0]
    net = (svc.get("networkConfiguration") or {}).get("awsvpcConfiguration")
    if not net or not net.get("subnets"):
        raise Refused(f"cannot read the network configuration of {service}")

    script_bytes, runner_bytes = script.read_bytes(), (HERE / "ecsx_task_runner.py").read_bytes()
    keys = [f"scripts/ecsx/{run_id}.py", f"scripts/ecsx/{run_id}.task_runner.py"]
    for key, local in zip(keys, (script, HERE / "ecsx_task_runner.py")):
        aws.run("s3", "cp", str(local), f"s3://{bucket}/{key}", "--quiet")
    try:
        urls = [aws.run("s3", "presign", f"s3://{bucket}/{k}", "--expires-in", str(PRESIGN_S)).strip() for k in keys]
        ov = overrides(container, urls[0], hashlib.sha256(script_bytes).hexdigest(), urls[1],
                       hashlib.sha256(runner_bytes).hexdigest(), extra)
        started = aws.json("ecs", "run-task", "--cluster", CLUSTER, "--task-definition", family,
                           "--launch-type", "FARGATE", "--count", "1", "--started-by", "ecsx-task",
                           "--network-configuration", json.dumps({"awsvpcConfiguration": net}),
                           "--overrides", json.dumps(ov),
                           "--tags", "key=App,value=crm", "key=Component,value=jobs")
        tasks, failures = started.get("tasks") or [], started.get("failures") or []
        if not tasks:
            raise Refused(f"run-task started nothing: {json.dumps(failures)[:300]}")
        task_arn = tasks[0]["taskArn"]
        log(f"started one-off task {task_arn.rsplit('/', 1)[-1]} ({family}); waiting for it to stop")
        deadline, pause = time.monotonic() + env_int("ECSX_TIMEOUT", 900), env_int("ECSX_POLL", 5)
        while True:
            t = (aws.json("ecs", "describe-tasks", "--cluster", CLUSTER, "--tasks", task_arn).get("tasks") or [{}])[0]
            if t.get("lastStatus") == "STOPPED":
                break
            if time.monotonic() > deadline:
                log(f"no STOPPED after {env_int('ECSX_TIMEOUT', 900)}s: task {task_arn.rsplit('/', 1)[-1]} may still "
                    f"run (it ends by itself at ECSX_SCRIPT_TIMEOUT); its log: {group} {stream_name(prefix, container, task_arn)}")
                return 3
            time.sleep(pause)
    finally:
        for k in keys:
            try:
                aws.run("s3", "rm", f"s3://{bucket}/{k}", "--quiet")
            except (RuntimeError, subprocess.TimeoutExpired):
                log(f"could not remove s3://{bucket}/{k}")

    exit_code = next((c.get("exitCode") for c in t.get("containers", []) if c.get("name") == container), None)
    if exit_code is None:
        log(f"the task stopped without an exit code: {t.get('stoppedReason', '?')}")
        return 4
    stream = stream_name(prefix, container, task_arn)
    text, ended = "", False
    for _ in range(env_int("ECSX_LOG_TRIES", 6)):  # the last events can reach the log a few seconds after STOPPED
        text, _rc, ended = split_output(log_messages(aws, group, stream))
        if ended:
            break
        time.sleep(pause)
    path = out_file(run_id)
    path.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    sys.stdout.flush()
    if not ended:
        log(f"the end marker is missing from the log (output may be cut): container exit {exit_code}")
        return exit_code or 4
    log(f"rc={exit_code} (output also in {path})")
    if exit_code == 0 and not text.strip() and os.environ.get("ECSX_ALLOW_EMPTY") != "1":
        log("rc=0 with no output at all (ECSX_ALLOW_EMPTY=1 when the script prints nothing)")
        return 5
    return exit_code


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--service", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("script")
    ap.add_argument("pairs", nargs="*")
    a = ap.parse_args(argv)
    try:
        return run(a.service, a.id, Path(a.script), a.pairs)
    except (Refused, RuntimeError) as e:
        log(str(e))
        return 2


if __name__ == "__main__":
    sys.exit(main())
