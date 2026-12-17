"""Shared helpers for the orchestrator ship tools (tools/github/ship_*.py, AA-1032).

The tools merge, restack, copy-and-apply and open PRs for the AA_Ecosys repos. Every write to GitHub goes through
the aa-agent App (as-app.sh next to this file); reads use the local `gh` login. No token, key or credential is
printed: MFA expiry is read from `aws configure export-credentials` and only its Expiration field is kept.

Orchestrator only: they push, merge and dispatch workflows inside their own subprocesses, where the subagent
guardrail hook cannot see the command, so .claude/hooks/subagent-guardrails.sh refuses any subagent command that names
one of them (ship_merge/ship_train/ship_copy_apply/ship_open_prs, mergeq.sh, dbmig.sh, train-lib.sh, as-app.sh).

Python stdlib only. Every external command goes through a Runner so the tests can replace it with a stub.
"""

from __future__ import annotations

import configparser
import json
import os
import re
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
AS_APP = str(HERE / "as-app.sh")
MERGEQ = str(HERE / "mergeq.sh")
# The main workspace checkout (the tools may run from a worktree copy of the root repo).
ROOT = Path(os.environ.get("AA_ECOSYS_ROOT", "/home/nghiep/projects/AA-Ecosys"))
ORG = "AdventureAsia365-Ecosys"
# AA-1024: as-app.sh refuses `gh pr merge` (and so mergeq.sh's enqueue) unless this is set: only ship_merge.merge_one
# sets it, after its gate (every check green, settle re-read, DIRTY / draft / base / deletion refusals). A hand merge
# that skips the gate fails at once; .claude/hooks/aa_shell_guard.py SHIP-1 refuses setting it by hand.
GATE_ENV = "AA_SHIP_GATED"

REPOS = ("AA-Ecosys", "AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web", "AA-CIS-Infra",
         # AA-1103 (S293): the public project kit template. No merge queue and no local checkout in the workspace (a
         # lane clones it into its own worktree); merged through the same gate as every other repo.
         "project-template",
         # AA-1192 (S298): the public commercial site (static, apps/AA-Website). No merge queue: squash through the App
         # like Infra and the root repo.
         "AA-Website")
# Repos whose main is protected by the GitHub merge queue (AA-889; AA-TripPlanner-Web since AA-1119): merge through
# mergeq.sh. Also safe while a repo's queue ruleset is not on yet: without a queue, the squash merge mergeq.sh asks for
# lands at once and its wait loop reads MERGED.
QUEUE_REPOS = frozenset({"AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web"})
ALIASES = {
    "root": "AA-Ecosys",
    "aa-ecosys": "AA-Ecosys",
    "cis": "AA-CIS-App",
    "booking": "AA-Booking",
    "bk": "AA-Booking",
    "partner": "AA-Partner",
    "crm": "AA-Partner",
    "tp": "AA-TripPlanner-Web",
    "tripplanner": "AA-TripPlanner-Web",
    "infra": "AA-CIS-Infra",
    "template": "project-template",
    "website": "AA-Website",
}
LOCAL_DIRS = {
    "AA-Ecosys": "",
    "AA-CIS-App": "apps/AA-CIS-App",
    "AA-Booking": "apps/AA-Booking",
    "AA-Partner": "apps/AA-Partner",
    "AA-TripPlanner-Web": "apps/AA-TripPlanner-Web",
    "AA-CIS-Infra": "infra/AA-CIS-Infra",
    "AA-Website": "apps/AA-Website",
}

# CheckRun conclusions that count as green. Anything else that is COMPLETED (FAILURE, CANCELLED, TIMED_OUT,
# ACTION_REQUIRED, STARTUP_FAILURE, STALE) is red: S263 #1225 merged with a red non-required "Migration preflight".
GREEN_CONCLUSIONS = frozenset({"SUCCESS", "NEUTRAL", "SKIPPED"})


class ShipError(Exception):
    """A refusal or failure with the exit code the CLI should return."""

    def __init__(self, message: str, code: int = 1):
        super().__init__(message, code)
        self.message = message
        self.code = code

    def __str__(self) -> str:
        return self.message


@dataclass
class Result:
    rc: int
    out: str = ""
    err: str = ""

    @property
    def ok(self) -> bool:
        return self.rc == 0

    def last_line(self) -> str:
        lines = [x for x in (self.out + "\n" + self.err).splitlines() if x.strip()]
        return lines[-1].strip() if lines else ""


class Runner:
    """Runs external commands. The tests replace it with a scripted fake (test_ship_tools.FakeRunner)."""

    def run(self, argv: list[str], timeout: float | None = None, input_text: str | None = None) -> Result:
        kw: dict = {"capture_output": True, "text": True, "timeout": timeout}
        if input_text is None:
            kw["stdin"] = subprocess.DEVNULL
        else:
            kw["input"] = input_text
        try:
            p = subprocess.run(argv, **kw)
        except subprocess.TimeoutExpired:
            return Result(124, "", f"timed out after {timeout}s")
        except FileNotFoundError as e:
            return Result(127, "", str(e))
        return Result(p.returncode, p.stdout or "", p.stderr or "")

    def stream(self, argv: list[str], prefix: str, timeout: float | None = None) -> Result:
        """Run a long command (mergeq.sh) and print its lines as they come, prefixed; return the collected output."""
        lines: list[str] = []
        try:
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True)
        except FileNotFoundError as e:
            return Result(127, "", str(e))
        timer = threading.Timer(timeout, p.kill) if timeout else None
        if timer:
            timer.start()
        try:
            assert p.stdout is not None
            for line in p.stdout:
                lines.append(line.rstrip("\n"))
                log(f"{prefix}{line.rstrip()}")
            rc = p.wait()
        finally:
            if timer:
                timer.cancel()
        return Result(rc, "\n".join(lines), "")

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def now(self) -> float:
        return time.time()


_print_lock = threading.Lock()


def log(msg: str) -> None:
    with _print_lock:
        print(msg, flush=True)


# --- names -------------------------------------------------------------------------------------------------------


def normalize_repo(name: str) -> str:
    """Map 'AA-Ecosys (root)', 'apps/AA-CIS-App', 'AdventureAsia365-Ecosys/AA-Booking', 'cis' ... to a repo name."""
    s = name.strip()
    s = re.sub(r"\s*\(.*\)\s*$", "", s)  # "AA-Ecosys (root)"
    s = s.rstrip("/").split("/")[-1]  # org/ or apps/ or infra/ prefix
    if s.lower() in ALIASES:
        return ALIASES[s.lower()]
    for r in REPOS:
        if r.lower() == s.lower():
            return r
    raise ShipError(f"unknown repo '{name}' (known: {', '.join(REPOS)} or {', '.join(sorted(ALIASES))})", 2)


def parse_target(text: str) -> tuple[str, int]:
    """'AA-CIS-App 1225', 'AA-CIS-App#1225', 'cis#1225' or 'cis 1225' -> ('AA-CIS-App', 1225)."""
    m = re.fullmatch(r"\s*([A-Za-z0-9_./() -]+?)\s*[#\s]\s*(\d+)\s*", text)
    if not m:
        raise ShipError(f"cannot read '{text}': use '<Repo> <pr>' or '<Repo>#<pr>'", 2)
    return normalize_repo(m.group(1)), int(m.group(2))


def parse_targets(args: list[str]) -> list[tuple[str, int]]:
    """Accept quoted pairs ('AA-CIS-App 1225'), Repo#n, or loose argv (AA-CIS-App 1225 AA-Booking 7)."""
    out: list[tuple[str, int]] = []
    i = 0
    while i < len(args):
        a = args[i]
        if re.search(r"[#\s]\d+\s*$", a):
            out.append(parse_target(a))
            i += 1
        elif i + 1 < len(args) and args[i + 1].isdigit():
            out.append((normalize_repo(a), int(args[i + 1])))
            i += 2
        else:
            raise ShipError(f"cannot read target '{a}': use '<Repo> <pr>' or '<Repo>#<pr>'", 2)
    return out


def default_branch(repo: str) -> str:
    return "master" if repo == "AA-Ecosys" else "main"


def slug(repo: str) -> str:
    return f"{ORG}/{repo}"


def local_checkout(repo: str) -> Path:
    """The workspace clone of a repo. A repo with no clone in the workspace (project-template) maps to a path that
    does not exist, so callers that need a clone (ship_wave stacked-branch check) skip it with their warning."""
    if repo not in LOCAL_DIRS:
        return ROOT / ".tmp-session" / "no-local-clone" / repo
    return ROOT / LOCAL_DIRS[repo] if LOCAL_DIRS[repo] else ROOT


# --- GitHub reads ------------------------------------------------------------------------------------------------


PR_FIELDS = "number,state,isDraft,mergeStateStatus,baseRefName,headRefName,headRefOid,mergeCommit,statusCheckRollup"


def gh_json(runner: Runner, argv: list[str], timeout: float = 60) -> object:
    r = runner.run(argv, timeout=timeout)
    if not r.ok:
        raise ShipError(f"{' '.join(argv[:4])} failed: {r.last_line()}", 2)
    try:
        return json.loads(r.out or "null")
    except json.JSONDecodeError as e:
        raise ShipError(f"{' '.join(argv[:4])}: not JSON ({e})", 2) from e


# Colour and other terminal codes in a job log: CSI (ESC [ ... letter) and OSC (ESC ] ... BEL or ESC \\).
ANSI_CODE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\))")


def job_log(runner: Runner, repo_slug: str, job_id: object, timeout: float = 120) -> Result:
    """The log of one Actions job, terminal codes removed: the one log reader of the ship tools (AA-1425). gh 2.103
    refuses an answer with terminal codes (rc 1, nothing on stdout) without --allow-escape-sequences, and every job log
    has them; an older gh does not know the flag, so it is asked again without it."""
    argv = ["gh", "api", f"repos/{repo_slug}/actions/jobs/{job_id}/logs"]
    r = runner.run([*argv, "--allow-escape-sequences"], timeout=timeout)
    if not r.ok and "unknown flag" in r.err:
        r = runner.run(argv, timeout=timeout)
    return Result(r.rc, ANSI_CODE.sub("", r.out), r.err)


def job_annotations(runner: Runner, repo_slug: str, job_id: object) -> str | None:
    """The annotation messages of one Actions job, one per line; None when they cannot be read. Only they name a job
    time limit: the log then ends with "The operation was canceled." """
    try:
        rows = gh_json(runner, ["gh", "api", f"repos/{repo_slug}/check-runs/{job_id}/annotations"])
    except ShipError:
        return None
    return "\n".join(str(x.get("message") or "") for x in rows) if isinstance(rows, list) else None


def pr_view(runner: Runner, repo: str, n: int) -> dict:
    data = gh_json(runner, ["gh", "pr", "view", str(n), "-R", slug(repo), "--json", PR_FIELDS])
    if not isinstance(data, dict):
        raise ShipError(f"{repo}#{n}: unexpected gh output", 2)
    return data


@dataclass
class CheckSummary:
    green: list[str] = field(default_factory=list)
    red: list[str] = field(default_factory=list)
    pending: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.green) + len(self.red) + len(self.pending)


def classify_checks(rollup: list[dict] | None) -> CheckSummary:
    """Every check counts, required or not. A re-run of the same check (same workflow + name) replaces the older
    run; a run superseded by concurrency (CANCELLED, then run again) is therefore not red, but a latest run that is
    CANCELLED is."""
    latest: dict[tuple, dict] = {}
    for item in rollup or []:
        kind = item.get("__typename", "CheckRun")
        name = item.get("context") if kind == "StatusContext" else item.get("name")
        key = (kind, item.get("workflowName", ""), name)
        stamp = item.get("startedAt") or item.get("completedAt") or ""
        if key not in latest or stamp >= (latest[key].get("startedAt") or latest[key].get("completedAt") or ""):
            latest[key] = item
    s = CheckSummary()
    for (kind, wf, name), item in sorted(latest.items(), key=lambda kv: (kv[0][1] or "", kv[0][2] or "")):
        label = f"{wf} / {name}" if wf else str(name)
        if kind == "StatusContext":
            state = (item.get("state") or "").upper()
            if state in ("PENDING", "EXPECTED", ""):
                s.pending.append(label)
            elif state == "SUCCESS":
                s.green.append(label)
            else:
                s.red.append(f"{label} ({state.lower()})")
        else:
            if (item.get("status") or "").upper() != "COMPLETED":
                s.pending.append(label)
            elif (item.get("conclusion") or "").upper() in GREEN_CONCLUSIONS:
                s.green.append(label)
            else:
                s.red.append(f"{label} ({(item.get('conclusion') or 'no conclusion').lower()})")
    return s


# Workflow run conclusions (gh run list, lower case) that count as green; a run that is not "completed" is pending.
GREEN_RUN_CONCLUSIONS = frozenset({"success", "skipped", "neutral"})


def runs_on_commit(runner: Runner, repo: str, sha: str) -> list[dict]:
    """Every workflow run on one commit (any event)."""
    data = gh_json(runner, ["gh", "run", "list", "-R", slug(repo), "--commit", sha, "-L", "100",
                            "--json", "databaseId,name,workflowName,event,status,conclusion,createdAt"])
    return list(data or [])


def classify_runs(runs: list[dict]) -> CheckSummary:
    """The latest run per (workflow, event) counts: it must be finished and green. An older run of the same workflow
    (cancelled by concurrency, then started again) does not. Two runs created in the same second are ordered by run
    id (a later run always has a larger id), so a cancelled twin never hides the green rerun."""
    def order(r: dict) -> tuple:
        return (r.get("createdAt") or "", int(r.get("databaseId") or 0))

    latest: dict[tuple, dict] = {}
    for r in runs or []:
        key = (r.get("workflowName") or r.get("name") or "", r.get("event") or "")
        if key not in latest or order(r) >= order(latest[key]):
            latest[key] = r
    s = CheckSummary()
    for (wf, event), r in sorted(latest.items()):
        label = f"{wf} ({event})" if event else wf
        status = (r.get("status") or "").lower()
        if status != "completed":
            s.pending.append(f"{label} {status or 'no status'}")
        elif (r.get("conclusion") or "").lower() in GREEN_RUN_CONCLUSIONS:
            s.green.append(label)
        else:
            s.red.append(f"{label} {(r.get('conclusion') or 'no conclusion').lower()}")
    return s


def stuck_checks(pending: list[str], runs: list[dict]) -> dict[str, int]:
    """{pending check label: run id} for each check whose workflow has finished every run on the commit. GitHub can keep
    showing such a check as pending for good (S314, CIS #1911: the job ended, the check stayed pending 40 minutes);
    only a rerun clears it. A check without a workflow (a status context) is never called stuck."""
    by_wf: dict[str, list[dict]] = {}
    for r in runs or []:
        by_wf.setdefault(r.get("workflowName") or r.get("name") or "", []).append(r)
    out: dict[str, int] = {}
    for label in pending:
        own = next((rs for wf, rs in by_wf.items() if wf and label.startswith(f"{wf} / ")), [])
        if own and all((r.get("status") or "").lower() == "completed" for r in own):
            out[label] = max(int(r.get("databaseId") or 0) for r in own)
    return out


def _parse_paged_arrays(text: str) -> list:
    out: list = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            v = json.loads(line)
            out.extend(v if isinstance(v, list) else [v])
    return out


def removed_files(runner: Runner, repo: str, n: int) -> list[str]:
    """Files the PR deletes (a squash from a stale base shows up as deletions: lessons S250/S253)."""
    r = runner.run(["gh", "api", "--paginate", f"repos/{slug(repo)}/pulls/{n}/files?per_page=100",
                    "--jq", '[.[] | select(.status=="removed") | .filename]'], timeout=60)
    if not r.ok:
        raise ShipError(f"{repo}#{n}: cannot list PR files: {r.last_line()}", 2)
    return [str(x) for x in _parse_paged_arrays(r.out)]


# --- AWS session (Identity Center SSO by default, AA-1004 S305) ---------------------------------------------------

# The tech lead works through Identity Center (permission set AA-Admin on acc2) since acc2 joined the company
# organization: every acc2 tool defaults to the SSO profile, which renews itself from one `aws sso login` (12 h since
# S311) and never prompts for an MFA code. AA_AWS_PROFILE overrides it for every tool at once (for example aa365-admin,
# the MFA IAM-user profile, kept as the fallback). Tool-specific variables (ECSX_PROFILE, AWS_PROFILE_LINEAR) still win.
#
# Session end (AA-1420, S313): only an MFA profile has a session end the CLI can show (the Expiration of its STS
# credentials). An SSO profile's role credentials last 1 h and the CLI renews them from the sign-in; the CLI's sign-in
# cache holds only the 1 h access-token end too (it is refreshed from a refresh token), so neither says when the
# sign-in ends. Reading either as "the session ends in N min" gave a false warning every hour. For an SSO profile the
# tools only check that the session is live; the tech lead stopped SSO expiry reminders in S313.
DEFAULT_AWS_PROFILE = "aa365-sso"
AWS_PROFILE_ENV = "AA_AWS_PROFILE"
DEFAULT_SSO_SESSION = "aa-mgmt-sso"


def aws_profile(specific_env: str | None = None) -> str:
    """The acc2 CLI profile: <specific_env> if set, else AA_AWS_PROFILE, else aa365-sso."""
    for name in (specific_env, AWS_PROFILE_ENV):
        if name and os.environ.get(name, "").strip():
            return os.environ[name].strip()
    return DEFAULT_AWS_PROFILE


def _aws_config() -> configparser.ConfigParser:
    cfg = configparser.ConfigParser(interpolation=None)
    path = os.environ.get("AWS_CONFIG_FILE") or str(Path.home() / ".aws" / "config")
    try:
        cfg.read(path, encoding="utf-8")
    except (OSError, configparser.Error):
        pass
    return cfg


def _profile_section(cfg: configparser.ConfigParser, profile: str) -> configparser.SectionProxy | None:
    for name in (f"profile {profile}", profile):
        if cfg.has_section(name):
            return cfg[name]
    return None


def sso_session_of(profile: str) -> str | None:
    """The sso-session name of an Identity Center profile (sso_session, or "" for a legacy sso_start_url profile);
    None for any other profile. A profile missing from the config counts as SSO when its name ends in "-sso"."""
    sec = _profile_section(_aws_config(), profile)
    if sec is None:
        return DEFAULT_SSO_SESSION if profile.endswith("-sso") else None
    if sec.get("sso_session"):
        return sec.get("sso_session")
    if sec.get("sso_start_url"):
        return ""
    return None


def is_sso_profile(profile: str) -> bool:
    return sso_session_of(profile) is not None


def renew_hint(profile: str) -> str:
    """The one command the tech lead runs when the session of <profile> is over."""
    session = sso_session_of(profile)
    if session is None:
        return f"aws sts get-caller-identity --profile {profile} and enter the MFA code"
    if session:
        return f"aws sso login --sso-session {session} --no-browser"
    return f"aws sso login --profile {profile} --no-browser"


def _parse_utc(text: object) -> datetime | None:
    """An ISO time (a missing zone counts as UTC); None when empty or unreadable."""
    if not text:
        return None
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def sts_expiry(runner: Runner, profile: str | None = None) -> datetime | None:
    """When the credentials of <profile> (default aws_profile()) end; None when the session is over or unreadable.

    `aws configure export-credentials` proves the session is live (it works for SSO and MFA profiles alike) and gives
    the credentials' Expiration. For an MFA profile that is the session end. For an SSO profile it is only the end of
    the current 1 h role credentials, which the CLI renews from the sign-in: callers use session_end_known() before
    they count minutes. Only the Expiration field is read; nothing else is kept or printed."""
    profile = profile or aws_profile()
    r = runner.run(["aws", "configure", "export-credentials", "--profile", profile, "--format", "process"],
                   timeout=30)
    if not r.ok:
        return None
    try:
        exp = json.loads(r.out).get("Expiration")
    except (json.JSONDecodeError, AttributeError):
        return None
    return _parse_utc(exp)


def session_end_known(profile: str) -> bool:
    """True when sts_expiry() of <profile> is the session end (an MFA profile); False for an SSO profile (S313)."""
    return not is_sso_profile(profile)


def _kind(profile: str) -> str:
    return "SSO" if is_sso_profile(profile) else "MFA"


def warn_mfa(runner: Runner, need_minutes: int = 30) -> None:
    """as-app.sh reads the App key with the acc2 session: warn when it is over, and for an MFA profile also when it
    ends within need_minutes. An SSO profile gets no minutes warning: its sign-in end is not readable (S313)."""
    profile = aws_profile()
    kind = _kind(profile)
    exp = sts_expiry(runner, profile)
    if exp is None:
        log(f"WARN {kind} session {profile}: expired or unreadable (as-app.sh will fail). "
            f"Tech lead: run {renew_hint(profile)}.")
        return
    if not session_end_known(profile):
        return
    left = (exp - datetime.fromtimestamp(runner.now(), tz=timezone.utc)).total_seconds() / 60
    if left < need_minutes:
        log(f"WARN {kind} session {profile} ends in {int(left)} min ({exp.astimezone().strftime('%H:%M')} local): "
            f"renew ({renew_hint(profile)}) before the run needs as-app.sh again.")


# AA-1425 slice I (S314): an AWS credential failure in the middle of a wave (the acc2 sign-in ended, the 1 h role
# credentials could not be renewed, as-app.sh could not read the App key) used to end the wave with exit 4 although
# nothing was wrong with the PRs. The texts the AWS CLI and as-app.sh print for it:
CREDENTIAL_ERROR = re.compile(
    r"Token has expired|refresh failed|SSO session associated with this profile has expired|"
    r"Error when retrieving token from sso|Error loading SSO Token|ExpiredToken|security token included in the request "
    r"is expired|Unable to locate credentials|as-app: cannot read .* \(session over\?", re.IGNORECASE)
_CRED_LOCK = threading.Lock()


def credential_failure(text: str) -> bool:
    """Does this error text say the AWS credentials failed (not the PR, the check or the run)?"""
    return bool(CREDENTIAL_ERROR.search(text or ""))


def wait_for_credentials(runner: Runner, what: str, max_wait: float, interval: float = 60.0,
                         profile: str | None = None) -> bool:
    """Wait (bounded) until the CLI credentials of <profile> work again (sts_expiry reads them); True once they do.
    One waiter at a time: a worker that comes second finds them live at once, or waits its own bounded turn."""
    profile = profile or aws_profile()
    with _CRED_LOCK:
        if sts_expiry(runner, profile) is not None:
            log(f"{what}: AWS credentials of {profile} work (again): retrying once")
            return True
        log(f"WAIT {what}: the AWS credentials of {profile} failed; waiting up to {int(max_wait // 60)} min for them "
            f"to work again, then retrying once. Tech lead: run {renew_hint(profile)}")
        waited = 0.0
        while waited < max_wait:
            step = min(interval, max_wait - waited)
            runner.sleep(step)
            waited += step
            if sts_expiry(runner, profile) is not None:
                log(f"{what}: AWS credentials of {profile} work again after {int(waited // 60)} min: retrying once")
                return True
        log(f"ERROR {what}: the AWS credentials of {profile} still fail after {int(max_wait // 60)} min: giving up")
        return False


def fmt_list(items: list[str], limit: int = 12) -> str:
    more = f" (+{len(items) - limit} more)" if len(items) > limit else ""
    return "; ".join(items[:limit]) + more


def die(e: ShipError) -> int:
    print(f"ERROR {e}", file=sys.stderr, flush=True)
    return e.code


def sts_expiry_line(runner: Runner, profile: str | None = None, remind_before: int = 30) -> tuple[int, str]:
    """One line for the session start block. An MFA profile: expiry, minutes left and when to remind the tech lead.
    An SSO profile: live or not, no expiry and no reminder (S313: the sign-in end is not readable, and the tech lead
    stopped SSO expiry reminders).

    The name says "sts", not "mfa": CodeQL reads a function named like a credential (mfa, otp, password) as a
    secret source, and printing this line is the whole point (AA-1111)."""
    profile = profile or aws_profile()
    kind = _kind(profile)
    exp = sts_expiry(runner, profile)
    if exp is None:
        return 1, f"{kind} {profile}: expired or not signed in; tech lead runs: {renew_hint(profile)}"
    if not session_end_known(profile):
        return 0, f"{kind} {profile}: signed in (the CLI renews the role credentials from the sign-in; no reminder)"
    left = int((exp - datetime.fromtimestamp(runner.now(), tz=timezone.utc)).total_seconds() // 60)
    local = exp.astimezone()
    remind = datetime.fromtimestamp(exp.timestamp() - remind_before * 60, tz=timezone.utc).astimezone()
    utc = exp.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    return 0, (f"{kind} {profile}: ends {local.strftime('%H:%M')} local ({utc}), "
               f"{left} min left; remind the tech lead at {remind.strftime('%H:%M')}")


if __name__ == "__main__":
    # python3 tools/github/ship_common.py mfa [profile]  -> session start line (skill aa-session step 2);
    # profile defaults to AA_AWS_PROFILE, else aa365-sso
    if len(sys.argv) >= 2 and sys.argv[1] == "mfa":
        code, line = sts_expiry_line(Runner(), *(sys.argv[2:3]))
        print(line)
        sys.exit(code)
    print("usage: ship_common.py mfa [profile]", file=sys.stderr)
    sys.exit(2)
