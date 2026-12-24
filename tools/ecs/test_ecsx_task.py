"""Run: python3 -m unittest discover -s tools/ecs -p 'test_*.py' (from the repo root). No AWS calls.

AA-1440, task mode of tools/ecs (the CRM one-off read task): the pure helpers of ecsx_task.py and the runner, then
the whole mode end to end through the wrapper against a scripted aws CLI whose run-task runs the container command on
this machine (the presigned URLs are file:// URLs, the task log is a file).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecsx_task as T  # noqa: E402
import ecsx_task_runner as TR  # noqa: E402

HERE = Path(__file__).resolve().parent

TD = {
    "family": "aa-crm-dev-ops-read",
    "containerDefinitions": [{
        "name": "ops-read", "image": "example.invalid/crm:abc123",
        "logConfiguration": {"logDriver": "awslogs",
                             "options": {"awslogs-group": "/ecs/example", "awslogs-stream-prefix": "ops-read"}},
    }],
}


class HelpersTest(unittest.TestCase):
    def test_only_the_crm_api_has_a_family(self):
        self.assertEqual(T.family_for("aa-crm-dev-api"), "aa-crm-dev-ops-read")
        for svc in ("aa-crm-dev-web", "aa-booking-dev-api", "aa-cis-dev-api"):
            with self.assertRaises(T.Refused):
                T.family_for(svc)

    def test_pairs_cannot_replace_the_task_variables(self):
        self.assertEqual(T.pairs_env(["LIMIT=20", "ECSX_SCRIPT_TIMEOUT=60"]),
                         [{"name": "LIMIT", "value": "20"}, {"name": "ECSX_SCRIPT_TIMEOUT", "value": "60"}])
        for bad in ("DATABASE_URL=x", "ECSX_RUNNER_URL=file:///x", "PYTHONPATH=/x", "A=b c", "1A=b"):
            with self.assertRaises(T.Refused, msg=bad):
                T.pairs_env([bad])

    def test_family_checks(self):
        self.assertEqual(T.check_family(TD), ("ops-read", "/ecs/example", "ops-read"))
        with_role = dict(TD, taskRoleArn="role/example")
        boot = {**TD, "containerDefinitions": [dict(TD["containerDefinitions"][0], image="example.invalid/crm:bootstrap")]}
        two = {**TD, "containerDefinitions": TD["containerDefinitions"] * 2}
        nolog = {**TD, "containerDefinitions": [dict(TD["containerDefinitions"][0], logConfiguration={})]}
        for bad in (with_role, boot, two, nolog):
            with self.assertRaises(T.Refused):
                T.check_family(bad)

    def test_boot_command_checks_the_runner_and_has_no_shell(self):
        cmd = T.boot_command()
        self.assertEqual(cmd[:2], ["python", "-c"])
        self.assertIn("ECSX_RUNNER_SHA", cmd[2])
        self.assertIn("sha256", cmd[2])
        ov = T.overrides("ops-read", "u1", "s1", "u2", "s2", [{"name": "LIMIT", "value": "5"}])
        names = [e["name"] for e in ov["containerOverrides"][0]["environment"]]
        self.assertEqual(names[:4], ["ECSX_SCRIPT_URL", "ECSX_SCRIPT_SHA", "ECSX_RUNNER_URL", "ECSX_RUNNER_SHA"])
        self.assertIn("LIMIT", names)
        self.assertLess(len(json.dumps(ov)), 8192)  # RunTask's limit on overrides

    def test_stream_name_and_output_split(self):
        self.assertEqual(T.stream_name("ops-read", "ops-read", "arn:x:task/cluster/abc123"), "ops-read/ops-read/abc123")
        text, rc, ended = T.split_output(["ECSX_TASK_STARTED", "Q_COLUMNS count", "0", "ECSX_TASK_RC=0"])
        self.assertEqual((text, rc, ended), ("Q_COLUMNS count\n0\n", 0, True))
        text, rc, ended = T.split_output(["ECSX_TASK_ERROR the script does not match its sha256"])
        self.assertEqual((rc, ended), (None, False))
        self.assertIn("ERROR", text)


class RunnerTest(unittest.TestCase):
    def test_read_only_dsn(self):
        self.assertEqual(TR.read_only_dsn("postgresql://u:p@h:5432/db"),
                         "postgresql://u:p@h:5432/db?default_transaction_read_only=on")
        self.assertEqual(TR.read_only_dsn("postgresql://u@h/db?sslmode=require&default_transaction_read_only=off"),
                         "postgresql://u@h/db?sslmode=require&default_transaction_read_only=on")

    def test_timeout_is_clamped(self):
        self.assertEqual(TR.script_timeout(None), 3300)
        self.assertEqual(TR.script_timeout("x"), 3300)
        self.assertEqual(TR.script_timeout("99999"), 10800)
        self.assertEqual(TR.script_timeout("0"), 1)

    def test_script_env_drops_urls(self):
        env = TR.script_env({"ECSX_SCRIPT_URL": "u", "ECSX_RUNNER_URL": "u", "DATABASE_URL": "postgresql://h/d",
                             "KEEP": "1"}, "/app")
        self.assertNotIn("ECSX_SCRIPT_URL", env)
        self.assertNotIn("ECSX_RUNNER_URL", env)
        self.assertTrue(env["DATABASE_URL"].endswith("default_transaction_read_only=on"))
        self.assertEqual((env["KEEP"], env["PYTHONPATH"]), ("1", "/app"))


FAKE_AWS = r'''#!/usr/bin/env python3
"""A scripted aws CLI for test_ecsx_task.py: S3 is a directory, run-task runs the container command here."""
import json, os, subprocess, sys
S3, LOG, WORK = os.environ["FAKE_S3"], os.environ["FAKE_LOG"], os.environ["FAKE_WORK"]
a = sys.argv[1:]
def opt(name):
    return a[a.index(name) + 1] if name in a else None
def local(uri):
    b, _, k = uri[5:].partition("/")
    return os.path.join(S3, b, k)
with open(LOG, "a") as f:
    f.write(" ".join(a[:2]) + "\n")
if a[:2] == ["ecs", "describe-task-definition"]:
    print(os.environ["FAKE_TD"])
elif a[:2] == ["ecs", "describe-services"]:
    print(json.dumps({"services": [{"networkConfiguration": {"awsvpcConfiguration": {
        "subnets": ["subnet-example"], "securityGroups": ["sg-example"], "assignPublicIp": "DISABLED"}}}]}))
elif a[:2] == ["s3", "cp"]:
    p = local(a[3]); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(open(a[2], "rb").read())
elif a[:2] == ["s3", "presign"]:
    print("file://" + local(a[2]))
elif a[:2] == ["s3", "rm"]:
    try:
        os.remove(local(a[2]))
    except FileNotFoundError:
        pass
elif a[:2] == ["ecs", "run-task"]:
    open(os.path.join(WORK, "network.json"), "w").write(opt("--network-configuration"))
    ov = json.loads(opt("--overrides"))["containerOverrides"][0]
    env = {"PATH": os.environ["PATH"], "DATABASE_URL": "postgresql://example@db.invalid/crm?sslmode=require",
           "ECSX_APP_DIR": os.environ["FAKE_APP"], "ECSX_TMP_DIR": os.environ["FAKE_TMP"]}
    env.update({e["name"]: e["value"] for e in ov["environment"]})
    cmd = [sys.executable] + ov["command"][1:]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    open(os.path.join(WORK, "events.json"), "w").write(json.dumps([l for l in (r.stdout + r.stderr).splitlines() if l]))
    open(os.path.join(WORK, "rc"), "w").write(str(r.returncode))
    print(json.dumps({"tasks": [{"taskArn": "arn:x:task/cluster/abc123"}], "failures": []}))
elif a[:2] == ["ecs", "describe-tasks"]:
    rc = int(open(os.path.join(WORK, "rc")).read())
    print(json.dumps({"tasks": [{"lastStatus": "STOPPED", "containers": [{"name": "ops-read", "exitCode": rc}]}]}))
elif a[:2] == ["logs", "get-log-events"]:
    assert opt("--log-stream-name") == "ops-read/ops-read/abc123", opt("--log-stream-name")
    events = json.loads(open(os.path.join(WORK, "events.json")).read())
    print(json.dumps({"events": [{"message": m} for m in events], "nextForwardToken": "f/1"}))
else:
    sys.exit("fake aws: unhandled " + " ".join(a))
'''


class TaskModeEndToEndTest(unittest.TestCase):
    """The wrapper picks task mode for aa-crm-dev-api, runs the script in the fake one-off task, keeps the output."""

    def run_mode(self, d: Path, script_text: str, *pairs: str, td: dict = TD, service: str = "aa-crm-dev-api",
                 **extra: str) -> subprocess.CompletedProcess:
        dirs = {x: d / x for x in ("bin", "s3", "work", "app", "tmp", "out")}
        for x in dirs.values():
            x.mkdir(exist_ok=True)
        (dirs["bin"] / "aws").write_text(FAKE_AWS)
        (dirs["bin"] / "aws").chmod(0o755)
        script = d / "crm-0123456789ab.py"
        script.write_text(script_text)
        env = dict(os.environ, PATH=f"{dirs['bin']}:{os.environ['PATH']}", FAKE_S3=str(dirs["s3"]),
                   FAKE_LOG=str(d / "aws.log"), FAKE_WORK=str(dirs["work"]), FAKE_APP=str(dirs["app"]),
                   FAKE_TMP=str(dirs["tmp"]), FAKE_TD=json.dumps({"taskDefinition": td}), ECSX_OUT_DIR=str(dirs["out"]),
                   ECSX_BUCKET="bucket-x", ECSX_SERVICE=service, ECSX_POLL="0", ECSX_TIMEOUT="60")
        env.pop("ECSX_MODE", None)
        env.update(extra)
        return subprocess.run(["bash", str(HERE / "ecsx.sh"), str(script), *pairs], env=env, capture_output=True,
                              text=True, timeout=120)

    def test_runs_read_only_keeps_output_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            p = self.run_mode(d, "import os\nprint('dsn', os.environ['DATABASE_URL'].rsplit('?', 1)[1])\n"
                                 "print('limit', os.environ['LIMIT'])\nprint('cwd', os.path.basename(os.getcwd()))\n",
                              "LIMIT=7")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("dsn sslmode=require&default_transaction_read_only=on", p.stdout)
            self.assertIn("limit 7", p.stdout)
            self.assertIn("cwd app", p.stdout)
            self.assertNotIn("ECSX_TASK_", p.stdout)
            outs = list((d / "out").glob("*-crm-0123456789ab.out"))
            self.assertEqual(len(outs), 1)
            self.assertRegex(outs[0].name, r"^\d{8}T\d{6}-\d+-\w+-[0-9a-f]{12}\.out$")  # tools/tour-sync OUTPUT
            self.assertEqual(outs[0].read_text(), p.stdout)
            log = (d / "aws.log").read_text()
            self.assertNotIn("execute-command", log)
            self.assertNotIn("list-tasks", log)
            self.assertEqual([f for f in (d / "s3").rglob("*") if f.is_file()], [])  # script + runner removed
            self.assertIn("sg-example", (d / "work" / "network.json").read_text())

    def test_script_exit_code_comes_back(self):
        with tempfile.TemporaryDirectory() as t:
            p = self.run_mode(Path(t), "import sys\nprint('half')\nsys.exit(3)\n")
            self.assertEqual(p.returncode, 3)
            self.assertIn("half", p.stdout)

    def test_empty_output_exits_5_unless_allowed(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.run_mode(Path(t), "pass\n").returncode, 5)
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.run_mode(Path(t), "pass\n", ECSX_ALLOW_EMPTY="1").returncode, 0)

    def test_refusals_run_nothing(self):
        boot = {**TD, "containerDefinitions": [dict(TD["containerDefinitions"][0], image="example.invalid/crm:bootstrap")]}
        cases = [({"td": boot}, ()), ({"td": dict(TD, taskRoleArn="role/example")}, ()),
                 ({}, ("DATABASE_URL=postgresql://other",)), ({"service": "aa-crm-dev-web"}, ())]
        for kwargs, pairs in cases:
            with self.subTest(kwargs=kwargs, pairs=pairs), tempfile.TemporaryDirectory() as t:
                d = Path(t)
                p = self.run_mode(d, "print('never')\n", *pairs, **kwargs)
                self.assertEqual(p.returncode, 2, p.stderr)
                log = (d / "aws.log").read_text() if (d / "aws.log").exists() else ""
                self.assertNotIn("run-task", log)
                self.assertNotIn("never", p.stdout)

    def test_resume_is_refused_in_task_mode(self):
        with tempfile.TemporaryDirectory() as t:
            env = dict(os.environ, ECSX_SERVICE="aa-crm-dev-api", PATH=f"{t}:{os.environ['PATH']}")
            p = subprocess.run(["bash", str(HERE / "ecsx.sh"), "--resume", "x"], env=env, capture_output=True,
                               text=True, timeout=30)
            self.assertEqual(p.returncode, 2)
            self.assertIn("--resume is for the local mode", p.stderr)


if __name__ == "__main__":
    unittest.main()
