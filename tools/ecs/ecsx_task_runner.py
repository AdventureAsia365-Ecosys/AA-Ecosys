"""The runner of a one-off read task (AA-1440, task mode of tools/ecs): runs INSIDE the task, stdlib only.

The task's command is a one-line bootstrap (ecsx_task.boot_command) that fetches this file from a presigned S3 GET URL,
checks its sha256 and executes it. This file then:
  1. fetches the script from ECSX_SCRIPT_URL and checks it against ECSX_SCRIPT_SHA;
  2. opens every database session of the script read-only: DATABASE_URL gets default_transaction_read_only=on, which
     asyncpg passes as a server setting (defence in depth: a script could still SET it off; the task has no AWS
     credentials at all, which is the real fence);
  3. runs the script with python, cwd /app and /app on sys.path, for at most ECSX_SCRIPT_TIMEOUT seconds (default 3300,
     at most 10800); its stdout and stderr go straight to the task log (the CRM log group, stream prefix ops-read);
  4. prints ECSX_TASK_RC=<rc> last and exits with the script's code, which becomes the container's exit code.
Lines starting with ECSX_TASK_ are markers: the local side drops them from the output it keeps.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import urllib.request
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

READ_ONLY_SETTING = "default_transaction_read_only"
DEFAULT_TIMEOUT_S, MAX_TIMEOUT_S = 3300, 10800
URL_ENV = ("ECSX_SCRIPT_URL", "ECSX_RUNNER_URL")


def read_only_dsn(dsn: str) -> str:
    """The DSN with default_transaction_read_only=on as its last query parameter (an earlier value is replaced)."""
    parts = urlsplit(dsn)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k != READ_ONLY_SETTING]
    query.append((READ_ONLY_SETTING, "on"))
    return urlunsplit(parts._replace(query=urlencode(query)))


def script_timeout(raw: str | None) -> int:
    try:
        value = int(raw) if raw else DEFAULT_TIMEOUT_S
    except ValueError:
        value = DEFAULT_TIMEOUT_S
    return max(1, min(value, MAX_TIMEOUT_S))


def script_env(env: dict[str, str], app_dir: str) -> dict[str, str]:
    """The script's environment: the task's, without the presigned URLs, with a read-only DSN and /app on sys.path."""
    out = {k: v for k, v in env.items() if k not in URL_ENV}
    if out.get("DATABASE_URL"):
        out["DATABASE_URL"] = read_only_dsn(out["DATABASE_URL"])
    out["PYTHONPATH"] = app_dir + (os.pathsep + out["PYTHONPATH"] if out.get("PYTHONPATH") else "")
    out["PYTHONUNBUFFERED"] = "1"
    return out


def mark(text: str) -> None:
    print(f"ECSX_TASK_{text}", flush=True)


def main() -> int:
    app_dir = os.environ.get("ECSX_APP_DIR", "/app")
    tmp_dir = os.environ.get("ECSX_TMP_DIR", "/tmp")
    try:
        with urllib.request.urlopen(os.environ["ECSX_SCRIPT_URL"], timeout=30) as r:  # noqa: S310 (presigned S3 GET)
            body = r.read()
    except Exception as e:  # noqa: BLE001 (any fetch failure ends the run with a marker)
        mark(f"ERROR fetch {type(e).__name__}")
        return 2
    if hashlib.sha256(body).hexdigest() != os.environ.get("ECSX_SCRIPT_SHA", ""):
        mark("ERROR the script does not match its sha256")
        return 2
    path = os.path.join(tmp_dir, "ecsx-task-script.py")
    with open(path, "wb") as f:
        f.write(body)
    mark("STARTED")
    try:
        rc = subprocess.run(  # noqa: S603 (the script this run shipped, checked above)
            [sys.executable, "-u", path], cwd=app_dir, env=script_env(dict(os.environ), app_dir),
            timeout=script_timeout(os.environ.get("ECSX_SCRIPT_TIMEOUT")),
        ).returncode
    except subprocess.TimeoutExpired:
        mark("TIMEOUT")
        rc = 124
    sys.stdout.flush()
    sys.stderr.flush()
    mark(f"RC={rc}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
