"""Tests for as-app.sh (AA-1425, S313 lesson 261): a git command run through it authenticates as the App even when a
`store` credential helper holds a personal token. Offline: aws, openssl, curl and gh are scripted; git is real.

Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent

FAKES = {
    "aws": 'printf -- "-----BEGIN PRIVATE KEY-----\\ninvented\\n-----END PRIVATE KEY-----\\n"\n',
    "openssl": 'if [ "$1" = base64 ]; then python3 -c "import sys,base64; '
               'sys.stdout.write(base64.b64encode(sys.stdin.buffer.read()).decode())"; else cat >/dev/null; '
               'printf sig; fi\n',
    "curl": 'printf "argv: %s\\n" "$*" >>"$HOME/curl.log"; sed "s/^/stdin: /" >>"$HOME/curl.log"; case "$*" in *access_tokens*) echo \'{"token": "app-installation-token"}\' ;; '
            '*) echo \'{"id": 42}\' ;; esac\n',
    "gh": 'if [ "$1" = auth ] && [ "$2" = git-credential ]; then cat >/dev/null; '
          'printf "username=x-access-token\\npassword=%s\\n" "$GH_TOKEN"; else echo "gh $*"; fi\n',
}


class CredentialHelperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="as-app-")
        self.home = Path(self.tmp.name) / "home"
        self.bin = Path(self.tmp.name) / "bin"
        self.home.mkdir()
        self.bin.mkdir()
        for name, body in FAKES.items():
            p = self.bin / name
            p.write_text("#!/bin/bash\n" + body)
            p.chmod(p.stat().st_mode | stat.S_IEXEC)
        # the S313 state: an old personal token in the store helper, plus gh's url-scoped helper (gh auth setup-git)
        (self.home / ".git-credentials").write_text("https://" + ":".join(("someone", "personal-token"))
                                                    + "@github.com\n")
        (self.home / ".gitconfig").write_text(
            "[credential]\n\thelper = store\n[credential \"https://github.com\"]\n\thelper = store\n"
            f"\thelper = !{self.bin / 'gh'} auth git-credential\n")
        self.env = {"PATH": f"{self.bin}:{os.environ['PATH']}", "HOME": str(self.home),
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "XDG_CONFIG_HOME": str(self.home)}

    def tearDown(self):
        self.tmp.cleanup()

    def fill(self, *prefix: str) -> str:
        p = subprocess.run([*prefix, "git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                           capture_output=True, text=True, env=self.env, cwd=self.tmp.name, timeout=60)
        return p.stdout + p.stderr

    def test_the_store_helper_would_answer_without_the_wrapper(self):
        self.assertIn("password=personal-token", self.fill())  # the failing state this guard is about

    def test_git_through_as_app_uses_the_app_token(self):
        out = self.fill("bash", str(HERE / "as-app.sh"), "--repos", "AA-Booking", "--")
        self.assertIn("password=app-installation-token", out)
        self.assertNotIn("personal-token", out)

    def test_non_git_command_still_runs_with_the_token(self):
        p = subprocess.run(["bash", str(HERE / "as-app.sh"), "--", "bash", "-c", "echo $GH_TOKEN"],
                           capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(p.stdout.strip(), "app-installation-token", p.stderr)

    def test_the_jwt_reaches_curl_on_stdin_not_in_its_arguments(self):
        for args in ([], ["--repos", "AA-Booking,AA-Partner"]):
            log = self.home / "curl.log"
            log.unlink(missing_ok=True)
            p = subprocess.run(["bash", str(HERE / "as-app.sh"), *args, "--", "cat"], input="caller stdin",
                               capture_output=True, text=True, env=self.env, timeout=60)
            self.assertEqual((p.returncode, p.stdout), (0, "caller stdin"), p.stderr)  # stdin is the command's
            lines = log.read_text().splitlines()
            argv = [x for x in lines if x.startswith("argv: ")]
            self.assertEqual(len(argv), 2)
            self.assertFalse([x for x in argv if "Bearer" in x or "Authorization" in x])
            self.assertEqual(len([x for x in lines if x.startswith("stdin: Authorization: Bearer ")]), 2)
            self.assertEqual('"repositories": ["AA-Booking", "AA-Partner"]' in argv[1], bool(args))
            self.assertNotIn("Bearer", p.stdout + p.stderr)

    def test_git_without_gh_is_refused(self):
        (self.bin / "gh").unlink()
        only = Path(self.tmp.name) / "only"  # the tools the helper needs, without any system gh
        only.mkdir()
        for tool in ("bash", "git", "python3", "dirname", "basename", "date", "tr", "cat", "sed", "env"):
            found = sys.executable if tool == "python3" else shutil.which(tool)  # not a version-manager shim
            if found:
                (only / tool).symlink_to(found)
        env = dict(self.env, PATH=f"{self.bin}:{only}")
        p = subprocess.run(["bash", str(HERE / "as-app.sh"), "--", "git", "status"], capture_output=True, text=True,
                           env=env, timeout=60)
        self.assertEqual(p.returncode, 4)
        self.assertIn("gh is not on PATH", p.stderr)


if __name__ == "__main__":
    unittest.main()
