"""Tests for ci_hygiene.py (AA-1024, S273). Offline: gh is a stub. Run: python3 -m unittest discover -s tools/github"""
from __future__ import annotations

import base64
import io
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ci_hygiene as h  # noqa: E402

NOW = datetime(2026, 11, 8, 12, 0, tzinfo=timezone.utc)
GB = 10**9

CLEAN_WF = textwrap.dedent("""
    on: push
    jobs:
      a:
        runs-on: ubuntu-24.04
        steps:
          - uses: ./.github/actions/release-bin
            with:
              tool: demotool
    """)
DIRTY_WF = textwrap.dedent("""
    on: pull_request
    jobs:
      build:
        runs-on: ubuntu-24.04
        steps:
          - uses: actions/setup-python@v7
            with:
              cache: pip
          - name: Fetch demotool
            run: curl -fsSL -o d.tgz https://github.com/demo-org/demotool/releases/download/v1.0.0/d.tar.gz
    """)
ACTION = "name: demo\nruns:\n  using: composite\n  steps:\n    - shell: bash\n      run: echo ok\n"


def c(cid, ref, size, key, accessed="2026-11-08T11:00:00Z"):
    return {"id": cid, "ref": ref, "key": key, "size_in_bytes": size, "last_accessed_at": accessed}


STATE = {
    "AA-CIS-App": {
        "caches": [c(1, "refs/heads/main", 5 * GB, "setup-uv-2-x86_64-unknown-linux-gnu-ubuntu-26.04-3.12.16-0123456789abcdef"),
                   c(2, "refs/pull/10/merge", 3 * GB, "setup-uv-2-x86_64-unknown-linux-gnu-ubuntu-26.04-3.12.16-fedcba9876543210"),
                   c(3, "refs/pull/11/merge", 1 * GB, "node-cache-Linux-x64-npm-0123456789abcdef0123"),
                   c(4, "refs/heads/gh-readonly-queue/main/pr-12-abc", GB // 2, "cache-trivy-2026-11-07",
                     "2026-11-08T08:00:00Z"),
                   c(5, "refs/heads/main", GB // 4, "codeql-overlay-base-database-1-0123456789ab-python-1-42474989735-1")],
        "open": [11], "files": {".github/workflows/ci.yml": DIRTY_WF, ".github/actions/demo/action.yml": ACTION}},
}


ORG_REPOS = [{"name": n, "visibility": "public", "archived": False} for n in h.REPOS]


class FakeGh:
    def __init__(self, state=STATE, broken=("AA-Partner",), org_repos=ORG_REPOS, no_actions=(), org_broken=False):
        self.state, self.broken, self.deleted = state, broken, []
        self.org_repos, self.no_actions, self.org_broken = org_repos, no_actions, org_broken

    def __call__(self, cmd, **kw):
        if "DELETE" in cmd:
            self.deleted.append(int(cmd[-1].rsplit("/", 1)[1]))
            return subprocess.CompletedProcess(cmd, 0, "", "")
        if any(a.startswith(f"orgs/{h.ORG}/repos") for a in cmd):
            if self.org_broken:
                return subprocess.CompletedProcess(cmd, 1, "", "HTTP 502")
            return subprocess.CompletedProcess(cmd, 0, "".join(json.dumps(r) + "\n" for r in self.org_repos), "")
        path = next(a for a in cmd if a.startswith("repos/"))
        repo = path.split("/")[2]
        if repo in self.broken:
            return subprocess.CompletedProcess(cmd, 1, "", "HTTP 502")
        if repo in self.no_actions and "/actions/caches" in path:
            return subprocess.CompletedProcess(cmd, 1, "", "gh: Resource not accessible by integration (HTTP 403)")
        st = self.state.get(repo, {"caches": [], "open": [], "files": {".github/workflows/a.yml": CLEAN_WF}})
        if path == f"repos/{h.ORG}/{repo}":
            return subprocess.CompletedProcess(cmd, 0, "main\n", "")
        if "/actions/caches" in path:
            return subprocess.CompletedProcess(cmd, 0, "".join(json.dumps(x) + "\n" for x in st["caches"]), "")
        if "/pulls" in path:
            return subprocess.CompletedProcess(cmd, 0, "".join(f"{n}\n" for n in st["open"]), "")
        if "/actions/secrets" in path:
            if "secrets" not in st:
                return subprocess.CompletedProcess(cmd, 1, "", "gh: Not Found (HTTP 404)")
            return subprocess.CompletedProcess(cmd, 0, "".join(f"{n}\n" for n in st["secrets"]), "")
        if "/git/trees/" in path:
            return subprocess.CompletedProcess(cmd, 0, "\n".join([*st["files"], "README.md", ".github/x.yml"]), "")
        if "/contents/" in path:
            text = st["files"][path.split("/contents/", 1)[1]]
            return subprocess.CompletedProcess(cmd, 0, base64.b64encode(text.encode()).decode() + "\n", "")
        raise AssertionError(cmd)


class Helpers(unittest.TestCase):
    def test_family_folds_hashes_dates_versions_and_run_ids(self):
        self.assertEqual(h.family("cache-trivy-2026-11-07"), "cache-trivy-*")
        self.assertEqual(h.family("codeql-overlay-base-database-1-0123456789ab-python-1-42474989735-1"),
                         "codeql-overlay-base-database-1-*-python-1-*-1")
        self.assertEqual(h.family("trivy-binary-v0.70.0-Linux-X64"), "trivy-binary-v*-Linux-X64")

    def test_ref_kind(self):
        self.assertEqual([h.ref_kind(r, "master") for r in ("refs/heads/master", "refs/pull/3/merge",
                                                             "refs/heads/gh-readonly-queue/master/pr-3-a",
                                                             "refs/heads/feature/x")],
                         ["default", "pull", "queue", "other"])


class Collect(unittest.TestCase):
    def test_red_over_the_threshold_and_on_an_uncached_download(self):
        row = h.collect("AA-CIS-App", warn_gb=8, run=FakeGh(), now=NOW, log=lambda m: None)
        self.assertEqual(row["bytes"], int(9.75 * GB))
        self.assertEqual(row["by_ref"]["pull"], 4 * GB)
        self.assertEqual(row["top"][0]["family"], "setup-uv-2-x86_64-unknown-linux-gnu-ubuntu-26.04-*-*")
        self.assertEqual((row["stale"], row["stale_bytes"]), (2, int(3.5 * GB)))  # PR 10 closed + the old queue ref
        self.assertEqual(len(row["red"]), 2)
        self.assertEqual(len(row["wl5"]), 1)
        self.assertIn("demotool/releases/download", row["wl5"][0])
        self.assertEqual(len(row["wl4"]), 1)

    def test_codeql_caches_do_not_count_toward_red(self):
        state = {"AA-TripPlanner-Web": {"caches": [
            c(1, "refs/heads/main", GB, "setup-uv-2-x86_64-unknown-linux-gnu-ubuntu-26.04-3.12.16-0123456789abcdef")] + [
            c(10 + i, "refs/heads/main", GB, f"codeql-overlay-base-database-1-0123456789ab-python-1-{i}-1")
            for i in range(9)], "open": [], "files": {".github/workflows/a.yml": CLEAN_WF}}}
        row = h.collect("AA-TripPlanner-Web", warn_gb=8, run=FakeGh(state=state), now=NOW, log=lambda m: None,
                        allowlist=[])
        self.assertEqual(row["bytes"], 10 * GB)
        self.assertEqual(row["codeql_bytes"], 9 * GB)
        self.assertEqual(row["red"], [])

    def test_clean_deletes_only_stale_and_lowers_the_usage(self):
        fake = FakeGh()
        row = h.collect("AA-CIS-App", warn_gb=8, clean=True, run=fake, now=NOW, log=lambda m: None)
        self.assertEqual(sorted(fake.deleted), [2, 4])
        self.assertEqual(row["deleted"], 2)
        self.assertEqual(row["red"], ["1 uncached external download(s)"])  # 6.25 GB left, under 8

    def test_main_exit_codes_and_table(self):
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            self.assertEqual(h.main(["--repos", "AA-CIS-App", "AA-Partner"], run=FakeGh(), now=NOW), 1)
        text = out.getvalue()
        self.assertIn("RED AA-CIS-App", text)
        self.assertIn("(CodeQL default setup: not configurable)", text)
        self.assertIn("??? AA-Partner", text)
        self.assertIn("--clean deletes them", text)
        with mock.patch("sys.stdout", io.StringIO()):
            self.assertEqual(h.main(["--repos", "AA-Booking"], run=FakeGh(), now=NOW), 0)
            self.assertEqual(h.main(["--repos", "AA-Booking", "AA-Partner"], run=FakeGh(), now=NOW), 2)
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            h.main(["--json", "--repos", "AA-CIS-App"], run=FakeGh(), now=NOW)
        self.assertEqual(json.loads(out.getvalue())["red"], 1)

    def test_local_root_scans_checkouts(self):
        with tempfile.TemporaryDirectory() as tmp:
            wf = Path(tmp, "apps", "AA-Booking", ".github", "workflows")
            wf.mkdir(parents=True)
            (wf / "ci.yml").write_text(DIRTY_WF, encoding="utf-8")
            row = h.collect("AA-Booking", warn_gb=8, local_root=Path(tmp), run=FakeGh(), now=NOW, log=lambda m: None)
        self.assertEqual(row["files"], 1)
        self.assertEqual(len(row["wl5"]), 1)

    def test_project_template_is_known_public_but_not_scanned(self):
        # AA-1134: the public project kit template is meant to stay. It is known to the org check only: the ci-bot
        # token of ci-hygiene.yml is scoped to REPOS, so scanning it would read as a permission finding every day.
        self.assertNotIn("project-template", h.REPOS)
        self.assertIn("project-template", h.KNOWN_PUBLIC)
        self.assertTrue(set(h.REPOS) <= set(h.KNOWN_PUBLIC))
        # S298 lesson (AA-Website sat in KNOWN_PUBLIC only, so the org-wide guards skipped it): a repo added to the
        # known list is scanned too, unless it is named here as known-but-not-scanned on purpose.
        self.assertEqual(set(h.KNOWN_PUBLIC) - set(h.REPOS), {"project-template"})
        self.assertEqual(set(h.LOCAL_DIRS), set(h.REPOS))
        self.assertEqual(h.unknown_public([{"name": "project-template", "visibility": "public"}]), [])
        self.assertEqual(h.unknown_public([{"name": "scratch-demo", "visibility": "public"}]), ["scratch-demo"])

    def test_website_is_known_public_and_scanned(self):
        # AA-1192 (S298): the public commercial site repo is meant to be public; AA-1271 scans it like the app repos.
        self.assertIn("AA-Website", h.KNOWN_PUBLIC)
        self.assertIn("AA-Website", h.REPOS)
        self.assertEqual(h.LOCAL_DIRS["AA-Website"], "apps/AA-Website")
        self.assertEqual(h.unknown_public([{"name": "AA-Website", "visibility": "public"}]), [])

    def test_workflow_token_scope_matches_repos(self):
        # The ci-bot token of ci-hygiene.yml covers exactly the scanned repos (a repo outside it reads as 403).
        wf = yaml.safe_load((Path(__file__).resolve().parents[2] / ".github/workflows/ci-hygiene.yml").read_text())
        self.assertEqual(tuple(wf["env"]["REPOS"].split(",")), h.REPOS)
        # AA-1271: the core fallback scope is REPOS without AA-Website (the App's installation before AA-1271).
        self.assertEqual(tuple(wf["env"]["REPOS_CORE"].split(",")), tuple(r for r in h.REPOS if r != "AA-Website"))
        steps = wf["jobs"]["hygiene"]["steps"]
        core = next(s for s in steps if s.get("id") == "app-core")
        self.assertEqual(core["with"]["repositories"], "${{ env.REPOS_CORE }}")
        self.assertEqual(core["with"]["permission-actions"], "read")
        measure = next(s for s in steps if s.get("id") == "measure")
        self.assertIn("steps.app-core.outputs.token", measure["env"]["GH_TOKEN"])


UPLOADS = textwrap.dedent("""
    on: push
    jobs:
      a:
        runs-on: ubuntu-24.04
        steps:
          - name: No retention
            uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
            with:
              name: report
              path: out/
          - uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
            with:
              name: short
              path: out/
              retention-days: 7
          - name: Long, no reason
            uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
            with:
              path: out/
              retention-days: 30
          # retention: the audit bundle is read at the monthly review
          - name: Long, with reason above
            uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
            with:
              path: out/
              retention-days: 45
          - name: Long, with reason inside
            uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
            with:
              path: out/
              retention-days: "90"  # retention: release evidence
          - name: Expression
            uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
            with:
              path: out/
              retention-days: ${{ inputs.days }}
          # - uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 (commented out)
          - name: Next step
            run: echo done
    """)
COMPOSITE_UPLOAD = textwrap.dedent("""
    name: demo
    runs:
      using: composite
      steps:
        - uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
          with:
            path: x
    """)


class RepoSecrets(unittest.TestCase):
    """S313 lesson 275 (AA-1425): dead repo secrets and deploy secrets outside an environment (warn)."""

    WF = ("on: push\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n      - run: ./push.sh\n"
          "        env:\n          TOKEN: ${{ secrets.DEMO_READ_TOKEN }}\n"
          "          HOOK: ${{ secrets['DEMO_PAGES_DEPLOY_HOOK'] }}\n")

    def test_unreferenced_and_deploy_secrets(self):
        out = h.repo_name_findings(["DEMO_READ_TOKEN", "VERCEL_DEPLOY_HOOK", "DEMO_PAGES_DEPLOY_HOOK"],
                                [(".github/workflows/ci.yml", self.WF)])
        self.assertEqual(len(out), 2, out)
        self.assertTrue(any(x.startswith("repo secret VERCEL_DEPLOY_HOOK: no workflow") for x in out))
        self.assertTrue(any("DEMO_PAGES_DEPLOY_HOOK: a deploy secret at repo level" in x for x in out))
        self.assertEqual(h.repo_name_findings(["DEMO_READ_TOKEN"], [("a.yml", self.WF)]), [])
        self.assertIn("secrets: inherit", h.repo_name_findings(["DEMO_OLD"], [("a.yml", "secrets: inherit\n")])[0])

    def test_collect_reports_them_without_red_and_says_when_unreadable(self):
        state = {"AA-Booking": {"caches": [], "open": [], "files": {".github/workflows/a.yml": CLEAN_WF},
                                "secrets": ["VERCEL_DEPLOY_HOOK"]}}
        row = h.collect("AA-Booking", warn_gb=8, run=FakeGh(state=state), now=NOW, log=lambda m: None, allowlist=[])
        self.assertEqual(len(row["repo_names"]), 1)
        self.assertEqual(row["red"], [])
        row = h.collect("AA-TripPlanner-Web", warn_gb=8, run=FakeGh(state={}), now=NOW, log=lambda m: None,
                        allowlist=[])
        self.assertIsNone(row["repo_names"])


class Retention(unittest.TestCase):
    def test_wl7_missing_and_long_without_reason(self):
        found = h.retention_findings(".github/workflows/u.yml", UPLOADS)
        self.assertEqual(len(found), 2, found)
        self.assertIn("without retention-days", found[0])
        self.assertTrue(found[0].startswith(".github/workflows/u.yml:8:WL7"))
        self.assertIn("keeps 30 days", found[1])

    def test_wl7_in_a_composite_action(self):
        self.assertEqual(len(h.retention_findings(".github/actions/demo/action.yml", COMPOSITE_UPLOAD)), 1)

    def test_comment_of_the_next_step_does_not_count_for_the_previous_one(self):
        text = textwrap.dedent("""
            jobs:
              a:
                steps:
                  - uses: actions/upload-artifact@0123456789abcdef0123456789abcdef01234567 # v6.0.0
                    with:
                      retention-days: 20
                  # retention: this belongs to the next step
                  - run: echo hi
            """)
        self.assertEqual(len(h.retention_findings("w.yml", text)), 1)

    def test_retention_scan_prints_annotations_and_exits_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            wf = Path(tmp, ".github", "workflows")
            wf.mkdir(parents=True)
            (wf / "u.yml").write_text(UPLOADS, encoding="utf-8")
            out = io.StringIO()
            with mock.patch("sys.stdout", out):
                self.assertEqual(h.main(["--retention-scan", tmp], run=FakeGh()), 0)
        text = out.getvalue()
        self.assertIn("::warning file=.github/workflows/u.yml,line=8::WL7", text)
        self.assertIn("2 warning(s)", text)

    def test_collect_reports_wl7_without_making_the_repo_red(self):
        state = {"AA-Booking": {"caches": [], "open": [], "files": {".github/workflows/u.yml": UPLOADS}}}
        row = h.collect("AA-Booking", warn_gb=8, run=FakeGh(state=state), now=NOW, log=lambda m: None)
        self.assertEqual(len(row["wl7"]), 2)
        self.assertEqual(row["red"], [])


SHA = "0123456789abcdef0123456789abcdef01234567"
SCAN_WF = textwrap.dedent(f"""
    on: push
    jobs:
      image:
        runs-on: ubuntu-24.04
        steps:
          - uses: actions/checkout@{SHA} # v6
          - uses: ./.github/actions/release-bin
          - uses: demo-sec/scan-action@{SHA} # v1, composite: runs demo-sec/setup-scanner inside
            with:
              skip-setup-scanner: "true"
          - uses: demo-cloud/login-action@{SHA} # node action
          # - uses: demo-old/retired-action@{SHA} (commented out)
          - uses: demo-new/unlisted-action@{SHA}
          - uses: docker://alpine:3
    """)
# Fixture action.yml files, by "owner/repo[/path]@ref": what remote_action() would read at the pinned SHA.
SCAN_ACTION = textwrap.dedent(f"""
    name: scan
    runs:
      using: composite
      steps:
        - if: inputs.skip-setup-scanner == 'false'
          uses: demo-sec/setup-scanner@{SHA}
        - uses: actions/cache@{SHA}
        - uses: ./helpers/report
        - uses: demo-sec/scan-action/upload@{SHA}
        - shell: bash
          run: scanner image
    """)
SETUP_ACTION = textwrap.dedent(f"""
    name: setup
    runs:
      using: composite
      steps:
        - uses: demo-tools/fetch-bin@{SHA}
    """)
NODE_ACTION = "name: login\nruns:\n  using: node24\n  main: dist/index.js\n"
ACTIONS = {f"demo-sec/scan-action@{SHA}": SCAN_ACTION, f"demo-sec/setup-scanner@{SHA}": SETUP_ACTION,
           f"demo-cloud/login-action@{SHA}": NODE_ACTION, f"demo-tools/fetch-bin@{SHA}": NODE_ACTION,
           f"demo-sec/scan-action/upload@{SHA}": NODE_ACTION}
DIRECT_ONLY = ["demo-sec/scan-action@*", "demo-cloud/login-action@*"]


class AllowList(unittest.TestCase):
    """WL8 (S273 lesson): the org allow-list must cover actions run inside third-party composite actions."""

    def fetcher(self, actions=ACTIONS):
        self.fetched = []

        def fetch(ref):
            self.fetched.append(ref)
            return actions.get(ref)
        return fetch

    def test_pattern_semantics(self):
        self.assertTrue(h.allowed(f"demo-sec/scan-action@{SHA}", ["demo-sec/scan-action@*"]))
        self.assertTrue(h.allowed(f"demo-sec/scan-action@{SHA}", ["demo-sec/*"]))
        self.assertTrue(h.allowed(f"demo-sec/scan-action@{SHA}", ["demo-sec/scan-action"]))
        self.assertTrue(h.allowed(f"demo-sec/scan-action@{SHA}", [f"demo-sec/scan-action@{SHA}"]))
        # a pattern names the full path: the repo's sub-action is not covered by the repo's line
        self.assertFalse(h.allowed(f"demo-sec/scan-action/upload@{SHA}", ["demo-sec/scan-action@*"]))
        self.assertFalse(h.allowed(f"demo-sec/scan-action@{SHA}", ["demo-sec/scan-action@v1"]))
        self.assertFalse(h.allowed(f"Demo-Sec/scan-action@{SHA}", ["demo-sec/scan-action@*"]))
        # GitHub-owned, local and docker actions are not governed by the list
        for ref in (f"actions/cache@{SHA}", f"github/codeql-action/init@{SHA}", "./.github/actions/x", "docker://a:1"):
            self.assertTrue(h.allowed(ref, []), ref)

    def test_nested_uses_of_a_listed_composite_action_are_findings(self):
        files = [(".github/workflows/image.yml", SCAN_WF)]
        found, unread = h.allowlist_findings(files, DIRECT_ONLY, self.fetcher())
        self.assertEqual(unread, [f"demo-new/unlisted-action@{SHA}"])
        text = "\n".join(found)
        self.assertIn(f".github/workflows/image.yml:14:WL8 demo-new/unlisted-action@{SHA} is not on the org", text)
        # nested, behind an `if:` that the caller turns off: still resolved by GitHub, still a finding
        self.assertIn(f":9:WL8 demo-sec/scan-action runs demo-sec/setup-scanner@{SHA} inside itself", text)
        # two levels deep: setup-scanner runs fetch-bin
        self.assertIn(f"runs demo-tools/fetch-bin@{SHA} inside itself", text)
        self.assertIn(f"runs demo-sec/scan-action/upload@{SHA} inside itself", text)
        self.assertNotIn("actions/cache", text)
        self.assertNotIn("helpers/report", text)
        self.assertNotIn("login-action", text)
        self.assertNotIn("retired-action", text)
        self.assertNotIn("alpine", text)
        self.assertEqual(len(found), 4, found)

    def test_complete_list_is_clean_and_each_action_is_read_once(self):
        files = [(".github/workflows/a.yml", SCAN_WF), (".github/workflows/b.yml", SCAN_WF)]
        patterns = [*DIRECT_ONLY, "demo-sec/setup-scanner@*", "demo-tools/*", "demo-sec/scan-action/upload@*",
                    "demo-new/unlisted-action@*"]
        found, _ = h.allowlist_findings(files, patterns, self.fetcher())
        self.assertEqual(found, [])
        self.assertEqual(len(self.fetched), len(set(self.fetched)))

    def test_composite_uses_of_node_and_broken_files(self):
        self.assertEqual(h.composite_uses(NODE_ACTION), [])
        self.assertEqual(h.composite_uses(None), [])
        self.assertEqual(h.composite_uses("runs: [unclosed"), [])
        self.assertEqual(len(h.composite_uses(SCAN_ACTION)), 4)

    def test_remote_action_reads_the_pinned_ref_through_gh(self):
        calls = []

        def run(cmd, **kw):
            calls.append(cmd)
            if f"repos/demo-sec/scan-action/contents/upload/action.yml?ref={SHA}" in cmd:
                return subprocess.CompletedProcess(cmd, 1, "", "HTTP 404")
            return subprocess.CompletedProcess(cmd, 0, base64.b64encode(NODE_ACTION.encode()).decode() + "\n", "")
        self.assertEqual(h.remote_action(f"demo-sec/scan-action/upload@{SHA}", run), NODE_ACTION)
        self.assertIn(f"repos/demo-sec/scan-action/contents/upload/action.yaml?ref={SHA}", calls[-1])

    def test_collect_is_red_on_wl8_and_the_shipped_list_parses(self):
        state = {"AA-Booking": {"caches": [], "open": [], "files": {".github/workflows/image.yml": SCAN_WF}}}
        row = h.collect("AA-Booking", warn_gb=8, run=FakeGh(state=state), now=NOW, log=lambda m: None,
                        allowlist=DIRECT_ONLY, fetch=self.fetcher())
        self.assertEqual(len(row["wl8"]), 4)
        self.assertEqual(row["red"], ["4 action(s) outside the org Actions allow-list (WL8)"])
        shipped = h.load_allowlist()
        self.assertIn("aquasecurity/setup-trivy@*", shipped)   # the S273 case
        self.assertTrue(all("/" in p and not p.startswith("#") for p in shipped), shipped)
        self.assertIsNone(h.load_allowlist(Path("/nonexistent/actions-allowlist.txt")))


class OrgAndPermissions(unittest.TestCase):
    def test_unknown_public_repo(self):
        repos = [*ORG_REPOS, {"name": "scratch-demo", "visibility": "public", "archived": False},
                 {"name": "private-notes", "visibility": "private", "archived": False}]
        self.assertEqual(h.unknown_public(repos), ["scratch-demo"])
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            self.assertEqual(h.main(["--json", "--repos", "AA-Booking"], run=FakeGh(org_repos=repos), now=NOW), 1)
        report = json.loads(out.getvalue())
        self.assertEqual(report["org"]["unknown_public"], ["scratch-demo"])
        self.assertEqual(report["red"], 1)
        self.assertEqual(report["warn_gb"], 8.0)

    def test_org_unreadable_is_an_error_not_a_finding(self):
        org = h.org_check(FakeGh(org_broken=True))
        self.assertEqual(org["unknown_public"], [])
        self.assertIn("HTTP 502", org["error"])

    def test_no_org_flag_skips_the_call(self):
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            h.main(["--json", "--no-org", "--repos", "AA-Booking"], run=FakeGh(org_broken=True), now=NOW)
        self.assertIsNone(json.loads(out.getvalue())["org"])

    def test_cache_403_keeps_the_repo_readable(self):
        row = h.collect("AA-CIS-App", warn_gb=8, run=FakeGh(no_actions=("AA-CIS-App",)), now=NOW, log=lambda m: None)
        self.assertIn("needs Actions: read", row["cache_error"])
        self.assertEqual(row["bytes"], 0)
        self.assertEqual(row["red"], ["1 uncached external download(s)"])
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            h.main(["--repos", "AA-CIS-App"], run=FakeGh(no_actions=("AA-CIS-App",)), now=NOW)
        self.assertIn("???: the token cannot read", out.getvalue())

    def test_other_cache_errors_still_mark_the_repo_unreadable(self):
        with mock.patch("sys.stdout", io.StringIO()):
            self.assertEqual(h.main(["--repos", "AA-Booking", "AA-Partner"], run=FakeGh(), now=NOW), 2)



class RemoteFilesParallelTest(unittest.TestCase):
    """S314: workflow files are read in parallel; the order and the failure behaviour stay those of the old loop."""

    def test_order_and_content(self):
        paths = [f".github/workflows/w{i:02d}.yml" for i in range(20)] + ["README.md"]
        with mock.patch.object(h, "tree_paths", return_value=paths), \
                mock.patch.object(h, "read_remote", side_effect=lambda repo, path, run: f"text of {path}"):
            got = h.remote_files("AA-Booking")
        self.assertEqual(got, [(p, f"text of {p}") for p in paths[:-1]])

    def test_a_failed_read_is_raised(self):
        def read(repo, path, run):
            if path.endswith("w3.yml"):
                raise h.cc.GhError("HTTP 502")
            return "ok"
        with mock.patch.object(h, "tree_paths", return_value=[f".github/workflows/w{i}.yml" for i in range(6)]), \
                mock.patch.object(h, "read_remote", side_effect=read), self.assertRaises(h.cc.GhError):
            h.remote_files("AA-Booking")


if __name__ == "__main__":
    unittest.main()



class OwnOrgWorkflowTest(unittest.TestCase):
    def test_own_org_reusable_workflow_is_allowed(self):
        """S285: the org's own reusable workflow (root docs-impact.yml) is allowed by the org policy itself."""
        ref = "AdventureAsia365-Ecosys/AA-Ecosys/.github/workflows/docs-impact.yml@" + "f" * 40
        self.assertFalse(h.is_third_party(ref))
        findings, unread = h.allowlist_findings([("w.yml", f"jobs:\n  a:\n    uses: {ref}\n")], [], lambda r: None)
        self.assertEqual((findings, unread), ([], []))

    def test_other_org_still_governed(self):
        self.assertTrue(h.is_third_party("someone/else@" + "a" * 40))


PIPE_WF = textwrap.dedent("""
    on: push
    jobs:
      smoke:
        runs-on: ubuntu-24.04
        steps:
          # curl -sI http://demo.test | grep -q x  (a comment: not a finding)
          - name: Headers
            run: |
              set -euo pipefail
              curl -sI http://localhost:3000/signed-out | grep -qi "^x-demo-header: on"
              curl -sf http://localhost:3000/health | jq . | grep --quiet ok
              curl -s http://localhost:3000/a \\
                -H 'Accept: text/plain' | grep -Eq 'ready|up'
              curl -sI http://localhost:3000/b -o "$RUNNER_TEMP/b.txt"
              grep -qi "^x-demo-header: on" "$RUNNER_TEMP/b.txt"
              curl -sf http://localhost:3000/c | jq -e '.ok == true'
              curl -s http://localhost:3000/d | grep -c ok
              curl -sf http://localhost:3000/e || echo down | grep -q down
              echo curl-free | grep -q curl
    """)
PIPE_ACTION = textwrap.dedent("""
    name: demo
    runs:
      using: composite
      steps:
        - shell: bash
          run: curl -s https://demo.test/status | sudo grep -q green
    """)


class CurlPipeGrep(unittest.TestCase):
    """WL9 (S294): `curl | grep -q` fails a pipefail step with SIGPIPE when grep exits before curl has written all."""

    def test_findings_and_non_findings(self):
        found = h.pipe_findings(".github/workflows/p.yml", PIPE_WF)
        self.assertEqual([f.split(":")[1] for f in found], ["11", "12", "13"], found)
        self.assertTrue(all(":WL9 curl piped into grep -q" in f for f in found))
        self.assertIn("write the response to a file", found[0])

    def test_composite_action(self):
        self.assertEqual(len(h.pipe_findings(".github/actions/demo/action.yml", PIPE_ACTION)), 1)

    def test_quiet_grep_options(self):
        self.assertTrue(h._quiet_grep("grep -q x"))
        self.assertTrue(h._quiet_grep(" egrep -Eqi x"))
        self.assertTrue(h._quiet_grep("grep --silent x"))
        self.assertFalse(h._quiet_grep("grep -c x"))
        self.assertFalse(h._quiet_grep("grep -e -q"))     # -e takes the next word as the pattern
        self.assertFalse(h._quiet_grep("grep -- -q"))
        self.assertFalse(h._quiet_grep("jq -q ."))

    def test_pipe_scan_prints_errors_and_exits_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            wf = Path(tmp, ".github", "workflows")
            wf.mkdir(parents=True)
            (wf / "p.yml").write_text(PIPE_WF, encoding="utf-8")
            out = io.StringIO()
            with mock.patch("sys.stdout", out):
                self.assertEqual(h.main(["--pipe-scan", tmp], run=FakeGh()), 1)
            text = out.getvalue()
            self.assertIn("::error file=.github/workflows/p.yml,line=11::WL9", text)
            self.assertIn("3 finding(s)", text)
            (wf / "p.yml").write_text(CLEAN_WF, encoding="utf-8")
            with mock.patch("sys.stdout", io.StringIO()):
                self.assertEqual(h.main(["--pipe-scan", tmp], run=FakeGh()), 0)

    def test_collect_is_red_on_wl9(self):
        state = {"AA-Booking": {"caches": [], "open": [], "files": {".github/workflows/p.yml": PIPE_WF}}}
        row = h.collect("AA-Booking", warn_gb=8, run=FakeGh(state=state), now=NOW, log=lambda m: None,
                        allowlist=[])
        self.assertEqual(len(row["wl9"]), 3)
        self.assertEqual(row["red"], ["3 curl piped into grep -q (WL9)"])

    def test_this_repo_is_clean(self):
        root = Path(__file__).resolve().parents[2]
        self.assertEqual(h.pipe_scan(h.local_files(root)), [])
