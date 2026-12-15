"""Local side of the no-S3 mode of tools/ecs/ecsx.sh (S257). Called by ecsx.sh; not meant to be run by hand.

For containers whose task role cannot write the bronze bucket (Booking, CRM), the output never goes through S3:
  1. ship   the script and ecsx_runner.py reach /tmp of the container, either through presigned S3 GET URLs that
            the container fetches with Python urllib (no curl in the Booking/CRM images; a GET needs no task-role
            permission) or, when that fails or ECSX_SHIP=inline, as base64 chunks inside the exec command itself;
            both files are checked against their sha256 before anything runs.
  2. start  the runner detaches (own session) and streams the output into /tmp/ecsx-<id>.out.
  3. read   short exec calls print byte ranges of that file as "ECSX_CHUNK" lines (base64 + CRC32); this side checks
            offset, length and CRC, prints the bytes, and asks again for anything the SSM terminal dropped.
  4. clean  after the .done marker and the last byte, the /tmp files are removed.

AA-1024 G3: a start the SSM session lost before the runner detached (S269: .out 0 bytes, no .done, no process) shows
as state "nostart" (no pid claim); poll() starts the run again ONCE (the claim makes a double start impossible). A run
whose process died without a result ("dead": a deploy, OOM or crash) stops the wait at once instead of after
ECSX_TIMEOUT. Every byte printed is also written to .tmp-session/ecsx/<run id>.out (ECSX_OUT_DIR), whose path is
printed at the end, so a long result survives a cut terminal (S267, S268).

Every exec call is bounded by a timeout (an SSM session can hang with no output, lesson log S253) and runs in its own
process group, so a cut call takes its session-manager-plugin with it.

  python3 ecsx_local.py --task ARN --container NAME --id ID [--resume OFFSET] <script.py> [VAR=value ...]
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import os
import re
import signal
import subprocess
import sys
import time
import zlib
from dataclasses import dataclass
from pathlib import Path

CLUSTER = "aa-cis-dev-cluster"
REGION = "us-west-1"
HERE = Path(__file__).resolve().parent
RUNNER = HERE / "ecsx_runner.py"
VAR_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=[A-Za-z0-9_.:,/@+-]*$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
MIN_READ_CHUNK = 128  # the smallest range poll() falls back to when a read comes back unreadable
CHUNK_RE = re.compile(
    r"ECSX_CHUNK (\d+) (\d+) (-?\d+) (run|missing|nostart|dead|rc=-?\d+) ([0-9a-f]{8}) ([A-Za-z0-9+/=]+|-)")
# Python code run with `python3 -c "..."` inside `sh -c '...'`: no quotes, $, backslash or backtick allowed in it.
FETCH_PY = ("import sys,urllib.request as u;a=sys.argv[1:];"
            "[u.urlretrieve(a[i],a[i+1]) for i in range(0,len(a),2)]")
VERIFY_PY = ("import sys,hashlib,pathlib;a=sys.argv[1:];"
             "sys.exit(0 if all(hashlib.sha256(pathlib.Path(a[i]).read_bytes()).hexdigest()==a[i+1] "
             "for i in range(0,len(a),2)) else 9)")


# S313 lesson guards (AA-1425): a pre-ship lint of the script text, run by ecsx.sh for both modes before anything
# reaches a container. Each refusal names its fix; ECSX_SKIP_LINT=1 skips the whole lint (the tech lead's call).
SENTRY_CALL_RE = re.compile(r"\bsentry_sdk\.(capture_message|capture_exception|init)\s*\(")
SETTINGS_IMPORT_RE = re.compile(r"^\s*(from\s+shared\s+import\s+[^\n]*\bsettings\b|from\s+shared\.settings\s+import|"
                                r"import\s+shared\.settings)", re.M)
SETTINGS_GET_RE = re.compile(r"(?<![\w.])settings\.get\(")
POOL_MAX_RE = re.compile(r"create_pool\((?:[^()]|\([^()]*\))*?\bmax_size\s*=\s*(\d+)", re.S)
SMALL_POOL_MAX_SIZE = 4  # S270: an app service that takes a second connection inside the first can hang on a small pool
RUNNING_RE = r"^scripts/out/\d{8}T\d{6}-\d+-%s\.txt\.running$"


def lint_script(text: str, pairs: list[str]) -> list[str]:
    """Refusals for a script about to run in a container (empty list = fine).

    - Sentry (S291): ecsx_runner drops SENTRY_DSN unless ECSX_KEEP_SENTRY=1, so a script that reports to Sentry
      needs the pair, or its event silently goes nowhere.
    - CIS settings cache (GRD-7): shared.settings.get() reads an in-process cache that a bare script never loaded;
      it does not return the live value unless settings.ensure_fresh(pool) ran first.
    """
    out = []
    if SENTRY_CALL_RE.search(text) and "ECSX_KEEP_SENTRY=1" not in pairs:
        out.append("this script reports to Sentry; prefix ECSX_KEEP_SENTRY=1 as a VAR=value pair after the script "
                   "path (ecsx_runner drops SENTRY_DSN without it)")
    if SETTINGS_IMPORT_RE.search(text) and SETTINGS_GET_RE.search(text) and "ensure_fresh(" not in text:
        out.append("settings.get() without settings.ensure_fresh(): the settings cache is empty in a script; call "
                   "settings.install(pool) and await settings.ensure_fresh(pool) before get()")
    return out


def lint_warnings(text: str) -> list[str]:
    """Printed, never a refusal. Pool size (S270): an app service that acquires a connection while it holds one
    deadlocks a small pool (create_staff hung with max_size=2, with no output). Many committed scripts that run only
    their own queries use 1 to 4 and are fine, so the text cannot decide it."""
    return [f"asyncpg.create_pool(max_size={m.group(1)}): a script that calls app services can hang with no output on "
            f"a pool this small; use max_size=6 (or the app pool) if it does"
            for m in POOL_MAX_RE.finditer(text) if int(m.group(1)) <= SMALL_POOL_MAX_SIZE]


def fresh_running(listing: str, base: str, now: float, max_age_s: int = 120) -> list[str]:
    """Keys of scripts/out/<ts>-<pid>-<base>.txt.running markers whose heartbeat is newer than max_age_s, read from
    `aws s3api list-objects-v2 --query 'Contents[].[Key,LastModified]' --output text` (lesson log: a second start of
    a paid script while the first one still runs)."""
    from datetime import datetime
    key_re = re.compile(RUNNING_RE % re.escape(base))
    keys = []
    for line in listing.splitlines():
        parts = line.split()
        if len(parts) < 2 or not key_re.match(parts[0]):
            continue
        try:
            ts = datetime.fromisoformat(parts[1].replace("Z", "+00:00")).timestamp()
        except ValueError:
            continue
        if now - ts < max_age_s:
            keys.append(parts[0])
    return keys


def env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


def out_file(run_id: str) -> Path:
    """Local copy of a run's output: <repo>/.tmp-session/ecsx/<run id>.out (or ECSX_OUT_DIR)."""
    d = Path(os.environ.get("ECSX_OUT_DIR") or HERE.parents[1] / ".tmp-session" / "ecsx")
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{run_id}.out"


def log(msg: str) -> None:
    print(f"ecsx: {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- pure helpers (unit-tested in test_ecsx.py)

def inline_chunks(data: bytes, size: int) -> list[str]:
    """Base64 of `data` split into pieces of at most `size` characters (each is one exec command argument)."""
    if size < 4:
        raise ValueError("chunk size must be at least 4")
    b64 = base64.b64encode(data).decode("ascii")
    return [b64[i:i + size] for i in range(0, len(b64), size)] or [""]


@dataclass
class ReadResult:
    data: bytes   # contiguous bytes accepted from `offset` on
    offset: int   # offset after them
    size: int     # output file size the container reported (-1: missing)
    state: str    # "run", "missing" or "rc=<n>"
    lines: int    # chunk lines accepted

    @property
    def finished(self) -> bool:
        return self.state.startswith("rc=") and self.offset >= self.size

    @property
    def rc(self) -> int:
        return int(self.state[3:]) if self.state.startswith("rc=") else -1


def parse_chunks(transcript: str, offset: int) -> ReadResult | None:
    """Accept ECSX_CHUNK lines from an exec transcript that continue exactly at `offset` and pass length + CRC.

    The transcript may hold session banners, carriage returns and a cut last line; parsing stops at the first line
    that does not fit, since the bytes after a gap cannot be used. None when not one line is usable.
    """
    got, pos, last = bytearray(), offset, None
    accepted = 0
    for m in CHUNK_RE.finditer(transcript):
        off, n, size, state, crc, b64 = int(m[1]), int(m[2]), int(m[3]), m[4], m[5], m[6]
        if off != pos:
            break
        try:
            data = b"" if b64 == "-" else base64.b64decode(b64, validate=True)
        except ValueError:
            break
        if len(data) != n or f"{zlib.crc32(data):08x}" != crc:
            break
        got += data
        pos += n
        last = (size, state)
        accepted += 1
    if last is None:
        return None
    return ReadResult(bytes(got), pos, last[0], last[1], accepted)


def ship_s3_command(run_id: str, url_script: str, url_runner: str, sha_script: str, sha_runner: str) -> str:
    s, r = f"/tmp/ecsx-{run_id}.py", f"/tmp/ecsx-{run_id}.runner.py"
    return (f"sh -c 'python3 -c \"{FETCH_PY}\" \"{url_script}\" {s} \"{url_runner}\" {r}"
            f" && python3 -c \"{VERIFY_PY}\" {s} {sha_script} {r} {sha_runner} && echo ECSX_SHIPPED'")


def inline_append_command(run_id: str, name: str, index: int, piece: str) -> str:
    # One file per piece (overwritten, never appended), so a retried call cannot duplicate data.
    return f"sh -c 'printf %s {piece} > /tmp/ecsx-{run_id}.{name}.b64.{index:04d} && echo ECSX_OK{index}'"


def inline_finish_command(run_id: str, sha_script: str, sha_runner: str) -> str:
    p = f"ecsx-{run_id}"
    # The glob sorts the zero-padded piece numbers in order.
    return (f"sh -c 'cd /tmp && cat {p}.s.b64.[0-9]* | python3 -m base64 -d > {p}.py && cat {p}.r.b64.[0-9]* | "
            f"python3 -m base64 -d > {p}.runner.py && rm -f {p}.s.b64.* {p}.r.b64.* && python3 -c \"{VERIFY_PY}\" "
            f"{p}.py {sha_script} {p}.runner.py {sha_runner} && echo ECSX_SHIPPED'")


def start_command(run_id: str, env_pairs: list[str]) -> str:
    env = " ".join(env_pairs) + " " if env_pairs else ""
    return (f"sh -c 'cd /tmp && {env}python3 /tmp/ecsx-{run_id}.runner.py local-start "
            f"/tmp/ecsx-{run_id}.py {run_id}'")


def read_command(run_id: str, offset: int, length: int, count: int) -> str:
    return f"python3 /tmp/ecsx-{run_id}.runner.py read {run_id} {offset} {length} {count}"


def clean_command(run_id: str) -> str:
    p = f"/tmp/ecsx-{run_id}"
    return (f"sh -c 'rm -f {p}.py {p}.runner.py {p}.out {p}.done {p}.done.tmp {p}.pid {p}.s.b64.* {p}.r.b64.*"
            " && echo ECSX_CLEANED'")


# ---------------------------------------------------------------- AWS calls (aws CLI, like the S3 mode)

class Aws:
    def __init__(self, task: str, container: str, profile: str):
        self.task, self.container, self.profile = task, container, profile

    def cli(self, *args: str, timeout: int = 60) -> str:
        p = subprocess.run(["aws", *args, "--profile", self.profile, "--region", REGION], capture_output=True,
                           text=True, timeout=timeout, check=True)
        return p.stdout

    def exec(self, command: str, timeout: int | None = None) -> str:
        """One ECS exec call; returns the transcript ('' when the call hung and was cut)."""
        timeout = timeout or env_int("ECSX_EXEC_TIMEOUT", 60)
        args = ["aws", "ecs", "execute-command", "--cluster", CLUSTER, "--task", self.task, "--container",
                self.container, "--interactive", "--command", command, "--profile", self.profile, "--region", REGION]
        p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            out, _ = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            out, _ = p.communicate()
            log(f"exec call cut after {timeout}s")
            out += b"\nECSX_EXEC_CUT\n"
        return out.decode("utf-8", "replace")


def ship(aws: Aws, run_id: str, script: bytes, runner: bytes, script_path: Path) -> bool:
    sha_s, sha_r = hashlib.sha256(script).hexdigest(), hashlib.sha256(runner).hexdigest()
    mode = os.environ.get("ECSX_SHIP", "auto")
    if mode not in ("auto", "s3", "inline"):
        raise SystemExit(f"ecsx: ECSX_SHIP must be auto, s3 or inline (got {mode})")
    if mode in ("auto", "s3"):
        bucket = os.environ.get("ECSX_BUCKET", "aa-cis-bronze-005097885195")
        keys = (f"scripts/ecsx/{run_id}.py", f"scripts/ecsx/{run_id}.runner.py")
        out = ""
        try:
            aws.cli("s3", "cp", str(script_path), f"s3://{bucket}/{keys[0]}", "--quiet")
            aws.cli("s3", "cp", str(RUNNER), f"s3://{bucket}/{keys[1]}", "--quiet")
            urls = [aws.cli("s3", "presign", f"s3://{bucket}/{k}", "--expires-in", "600").strip() for k in keys]
            out = aws.exec(ship_s3_command(run_id, urls[0], urls[1], sha_s, sha_r))
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            log(f"S3 upload/presign failed ({e.__class__.__name__})")
        finally:
            for k in keys:
                subprocess.run(["aws", "s3", "rm", f"s3://{bucket}/{k}", "--quiet", "--profile", aws.profile,
                                "--region", REGION], capture_output=True, check=False)
        if "ECSX_SHIPPED" in out:
            log("script shipped through a presigned S3 URL")
            return True
        if mode == "s3":
            log("presigned S3 fetch not confirmed (ECSX_SHIP=s3, no fallback)")
            return False
        log("presigned S3 fetch not confirmed; shipping inline")
    size = env_int("ECSX_INLINE_CHUNK", 2000)
    for name, data in (("s", script), ("r", runner)):
        pieces = inline_chunks(data, size)
        for i, piece in enumerate(pieces):
            for attempt in range(3):
                if f"ECSX_OK{i}" in aws.exec(inline_append_command(run_id, name, i, piece)):
                    break
                log(f"inline piece {name}{i} not confirmed (attempt {attempt + 1} of 3)")
        log(f"shipped {name} inline in {len(pieces)} chunk(s)")
    out = aws.exec(inline_finish_command(run_id, sha_s, sha_r))
    if "ECSX_SHIPPED" in out:
        return True
    log("inline ship not confirmed (sha256 check failed or output dropped); trying to start anyway")
    return True


def poll(aws: Aws, run_id: str, offset: int, restart=None, sink=None) -> tuple[bool, int]:
    """Print the output from `offset` on (and append it to `sink`). Returns (finished, rc); rc 3/4 with
    finished=False means gave up. `restart` (a callable) is called once when the start never reached the container."""
    length, count = env_int("ECSX_READ_CHUNK", 1024), env_int("ECSX_READ_LINES", 1)
    wait, pause, max_misses = env_int("ECSX_TIMEOUT", 900), env_int("ECSX_POLL", 3), env_int("ECSX_MAX_MISSES", 8)
    nostart_reads = env_int("ECSX_NOSTART_READS", 3)
    deadline, misses, nostart = time.monotonic() + wait, 0, 0
    while True:
        res = parse_chunks(aws.exec(read_command(run_id, offset, length, count)), offset)
        if res is not None and res.state == "nostart":
            nostart += 1
            if nostart >= nostart_reads:
                if restart is None:
                    log(f"the start never reached the container ({nostart} reads: no pid claim)")
                    return False, 4
                log("the start was lost before the runner detached (no pid claim): starting the run again, once")
                restart()
                restart, nostart = None, 0
            time.sleep(2)
            continue
        if res is None and length > MIN_READ_CHUNK:
            # S285: some SSM transcripts break a long ECSX_CHUNK line at the same offset on every read (AA-1138: always
            # at byte 2048 with 1024-byte reads, fine with 512). Halve the range and read the same offset again.
            length = max(MIN_READ_CHUNK, length // 2)
            log(f"unreadable read at offset {offset}: reading {length}-byte ranges from here")
            continue
        if res is None or res.state == "missing":
            misses += 1
            if misses >= max_misses:
                why = "no output file in the container" if res else "no readable ECSX_CHUNK line"
                log(f"giving up after {misses} reads ({why}); files kept: /tmp/ecsx-{run_id}.*")
                return False, 4
            time.sleep(2)
            continue
        misses = 0
        if res.data:
            sys.stdout.buffer.write(res.data)
            sys.stdout.buffer.flush()
            if sink is not None:
                sink.write(res.data)
                sink.flush()
        offset = res.offset
        if res.finished:
            log(f"{res.state} bytes={res.size}")
            if res.rc == 0 and res.size == 0 and os.environ.get("ECSX_ALLOW_EMPTY") != "1":
                # Lesson log: rc=0 with 0 bytes is a lost capture far more often than a silent script. Never rerun on
                # our own (the script may write); the files stay for a look.
                log(f"empty output with rc=0: capture likely lost; rerun by hand if the script is read-only, or set "
                    f"ECSX_ALLOW_EMPTY=1 if it prints nothing; files kept: /tmp/ecsx-{run_id}.*")
                return False, 5
            return True, res.rc
        if res.state == "dead" and offset >= res.size:
            log(f"the script process is gone without a result (a deploy, OOM or crash killed it) after {offset} "
                f"bytes; files kept: /tmp/ecsx-{run_id}.*")
            return False, 4
        if not res.data:
            if time.monotonic() > deadline:
                log(f"no result after {wait}s; resume with: tools/ecs/ecsx.sh --resume {run_id} {offset}")
                return False, 3
            time.sleep(pause)


def main(argv: list[str]) -> int:
    if argv[:1] == ["--lint"]:  # the shell side: --lint <script.py> [VAR=value ...]
        if os.environ.get("ECSX_SKIP_LINT") == "1":
            return 0
        text = Path(argv[1]).read_text(errors="replace")
        for w in lint_warnings(text):
            log(f"WARN {w}")
        problems = lint_script(text, argv[2:])
        for p in problems:
            log(f"refused: {p}")
        return 2 if problems else 0
    if argv[:1] == ["--fresh-running"]:  # the shell side: listing on stdin -> live marker keys, one per line
        max_age = int(argv[2]) if len(argv) > 2 else 120
        print("\n".join(fresh_running(sys.stdin.read(), argv[1], time.time(), max_age)))
        return 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", required=True)
    ap.add_argument("--container", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--resume", type=int, default=None, help="only read from this offset (run already started)")
    ap.add_argument("script", nargs="?")
    ap.add_argument("env", nargs="*")
    a = ap.parse_args(argv)
    if not ID_RE.match(a.id):
        raise SystemExit(f"ecsx: bad id: {a.id}")
    bad = [kv for kv in a.env if not VAR_RE.match(kv)]
    if bad:
        raise SystemExit(f"ecsx: bad VAR=value: {bad[0]}")
    # ECSX_PROFILE, else AA_AWS_PROFILE, else the Identity Center profile (AA-1004 S305), as in ecsx's shell side.
    aws = Aws(a.task, a.container, os.environ.get("ECSX_PROFILE") or os.environ.get("AA_AWS_PROFILE") or "aa365-sso")
    offset = 0
    if a.resume is None:
        script_path = Path(a.script or "")
        if not script_path.is_file():
            raise SystemExit("ecsx: script not found")
        if not ship(aws, a.id, script_path.read_bytes(), RUNNER.read_bytes(), script_path):
            return 5
        if "ECSX_STARTED" not in aws.exec(start_command(a.id, a.env)):
            log("started (session output not seen, normal when SSM drops it); reading the output")
    else:
        offset = a.resume
    log(f"run id {a.id}")
    restart = None
    if a.resume is None:
        def restart() -> None:
            aws.exec(start_command(a.id, a.env))
    local = out_file(a.id)
    with open(local, "ab" if a.resume is not None else "wb") as sink:
        finished, rc = poll(aws, a.id, offset, restart=restart, sink=sink)
    log(f"output also in {local}")
    if not finished:
        return rc
    if os.environ.get("ECSX_KEEP") == "1":
        log(f"ECSX_KEEP=1: files kept in /tmp/ecsx-{a.id}.*")
    elif "ECSX_CLEANED" not in aws.exec(clean_command(a.id)):
        log(f"clean-up not confirmed; files may remain: /tmp/ecsx-{a.id}.*")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
