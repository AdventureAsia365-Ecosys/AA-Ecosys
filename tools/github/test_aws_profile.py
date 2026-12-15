"""AA-1004 (S305): every acc2 root tool defaults to the Identity Center profile aa365-sso, AA_AWS_PROFILE overrides it.

Offline: a temporary AWS config; every aws call is scripted (FakeRunner) or never made.
Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ship_common
import ship_deploy
from ship_common import Result
from ship_fakes import FakeRunner

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent

CONFIG = """\
[profile aa365-sso]
sso_session = aa-mgmt-sso
sso_account_id = 111122223333
sso_role_name = AA-Admin
region = us-west-1

[profile legacy-sso]
sso_start_url = https://example.awsapps.com/start
sso_region = us-east-1

[profile aa365-admin]
role_arn = arn:aws:iam::111122223333:role/demo-admin
source_profile = demo-user
mfa_serial = arn:aws:iam::111122223333:mfa/demo-user

[sso-session aa-mgmt-sso]
sso_start_url = https://example.awsapps.com/start
sso_region = us-east-1
"""


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


def _load_linear_api():
    spec = importlib.util.spec_from_file_location("linear_api_under_test", TOOLS / "linear" / "linear_api.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Hermetic(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="aws-profile-")
        self.dir = Path(self._tmp.name)
        cfg = self.dir / "config"
        cfg.write_text(CONFIG, encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if k not in ("AA_AWS_PROFILE", "ECSX_PROFILE", "AWS_PROFILE_LINEAR")}
        env["AWS_CONFIG_FILE"] = str(cfg)
        self._env = mock.patch.dict(os.environ, env, clear=True)
        self._env.start()

    def tearDown(self):
        self._env.stop()
        self._tmp.cleanup()


class ProfileChoiceTest(_Hermetic):
    def test_default_is_the_sso_profile(self):
        self.assertEqual(ship_common.aws_profile(), "aa365-sso")
        self.assertEqual(ship_deploy.exec_profile(), "aa365-sso")
        self.assertEqual(_load_linear_api().aws_profile(), "aa365-sso")

    def test_one_variable_overrides_every_tool(self):
        os.environ["AA_AWS_PROFILE"] = "aa365-admin"
        self.assertEqual(ship_common.aws_profile(), "aa365-admin")
        self.assertEqual(ship_deploy.exec_profile(), "aa365-admin")
        self.assertEqual(_load_linear_api().aws_profile(), "aa365-admin")

    def test_tool_specific_variables_still_win(self):
        os.environ.update({"AA_AWS_PROFILE": "aa365-admin", "ECSX_PROFILE": "demo-exec",
                           "AWS_PROFILE_LINEAR": "demo-linear"})
        self.assertEqual(ship_deploy.exec_profile(), "demo-exec")
        self.assertEqual(_load_linear_api().aws_profile(), "demo-linear")
        self.assertEqual(ship_common.aws_profile(), "aa365-admin")

    def test_blank_variable_falls_through(self):
        os.environ["AA_AWS_PROFILE"] = "  "
        self.assertEqual(ship_common.aws_profile(), "aa365-sso")


class SsoDetectionTest(_Hermetic):
    def test_kinds_from_the_config(self):
        self.assertEqual(ship_common.sso_session_of("aa365-sso"), "aa-mgmt-sso")
        self.assertEqual(ship_common.sso_session_of("legacy-sso"), "")
        self.assertIsNone(ship_common.sso_session_of("aa365-admin"))
        self.assertTrue(ship_common.is_sso_profile("legacy-sso"))
        self.assertFalse(ship_common.is_sso_profile("aa365-admin"))

    def test_profile_missing_from_the_config_goes_by_its_name(self):
        self.assertEqual(ship_common.sso_session_of("other-sso"), "aa-mgmt-sso")
        self.assertIsNone(ship_common.sso_session_of("demo"))

    def test_renew_hints(self):
        self.assertEqual(ship_common.renew_hint("aa365-sso"), "aws sso login --sso-session aa-mgmt-sso --no-browser")
        self.assertEqual(ship_common.renew_hint("legacy-sso"), "aws sso login --profile legacy-sso --no-browser")
        self.assertEqual(ship_common.renew_hint("aa365-admin"),
                         "aws sts get-caller-identity --profile aa365-admin and enter the MFA code")


class SsoExpiryTest(_Hermetic):
    T0 = 1_793_156_400.0  # 2026-10-28T03:00:00Z

    def runner(self, creds_exp: str | None) -> FakeRunner:
        body = {"Version": 1, "AccessKeyId": "AKIAEXAMPLE", "SecretAccessKey": "SECRET-not-to-print"}
        if creds_exp:
            body["Expiration"] = creds_exp
        r = FakeRunner().on(("aws", "configure", "export-credentials"), js(body))
        r.t = self.T0
        return r

    def test_sso_profile_reports_live_without_an_expiry(self):
        # AA-1420 (S313): the 1 h credentials (and the CLI's 1 h access-token end) are not the sign-in end; the line
        # says live, gives no minutes and no reminder, and no warning is printed
        r = self.runner("2026-10-28T03:20:00+00:00")
        code, line = ship_common.sts_expiry_line(r)
        self.assertEqual(code, 0)
        self.assertEqual(line, "SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; "
                               "no reminder)")
        argv = r.called("aws", "configure", "export-credentials")[0]
        self.assertEqual(argv[argv.index("--profile") + 1], "aa365-sso")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ship_common.warn_mfa(r, need_minutes=60)
        self.assertEqual(out.getvalue(), "")
        self.assertFalse(ship_common.session_end_known("aa365-sso"))
        self.assertFalse(ship_common.session_end_known("legacy-sso"))
        self.assertTrue(ship_common.session_end_known("aa365-admin"))

    def test_expiry_is_the_credentials_expiration(self):
        exp = ship_common.sts_expiry(self.runner("2026-10-28T03:40:00Z"))
        self.assertEqual(exp.isoformat(), "2026-10-28T03:40:00+00:00")
        self.assertIsNone(ship_common.sts_expiry(self.runner(None)))

    def test_mfa_profile_keeps_the_countdown_and_the_warning(self):
        os.environ["AA_AWS_PROFILE"] = "aa365-admin"
        r = self.runner("2026-10-28T03:40:00Z")
        code, line = ship_common.sts_expiry_line(r)
        self.assertEqual(code, 0)
        self.assertIn("MFA aa365-admin: ends", line)
        self.assertIn("(2026-10-28T03:40Z), 40 min left; remind the tech lead at", line)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ship_common.warn_mfa(r, need_minutes=60)
        self.assertIn("WARN MFA session aa365-admin ends in 40 min", out.getvalue())

    def test_no_sign_in_cache_is_read(self):
        # the CLI's token cache is never opened (it holds the access and refresh tokens)
        real_open = open
        seen = []

        def spy(path, *a, **k):
            seen.append(str(path))
            return real_open(path, *a, **k)

        with mock.patch("builtins.open", spy), mock.patch.object(Path, "read_text", side_effect=AssertionError):
            ship_common.sts_expiry_line(self.runner("2026-10-28T03:40:00Z"))
        self.assertFalse([p for p in seen if "/sso/cache" in p], seen)

    def test_failed_export_means_signed_out_and_prints_no_secret(self):
        r = FakeRunner().on(("aws",), Result(255, "", "Token has expired"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ship_common.warn_mfa(r)
        text = out.getvalue()
        self.assertIn("WARN SSO session aa365-sso: expired or unreadable", text)
        self.assertIn("aws sso login --sso-session aa-mgmt-sso --no-browser", text)
        for secret in ("SECRET-not", "AKIA"):
            self.assertNotIn(secret, text)

    def test_exec_guard_hint_follows_the_profile(self):
        r = FakeRunner()
        r.on(("--paginate",), js(["api/x.py"]))
        r.on(("s3api", "list-objects-v2"), Result(255, "", "Token has expired"))
        os.environ["ECSX_BUCKET"] = "demo-scripts-bucket"
        with self.assertRaises(ship_common.ShipError) as cm:
            ship_deploy.exec_guard(r, "AA-CIS-App", 7)
        self.assertIn("aws sso login --sso-session aa-mgmt-sso --no-browser", str(cm.exception))


class ShellDefaultsTest(unittest.TestCase):
    """The shell tools and the App config use the same default and the same override variable."""

    def test_apps_env_key_profile(self):
        env = (HERE / "apps.env").read_text(encoding="utf-8")
        self.assertRegex(env, r"(?m)^key_profile=aa365-sso$")

    def test_app_helper_honours_the_override_before_reading_the_key(self):
        text = (HERE / "as-app.sh").read_text(encoding="utf-8")
        override = text.index('key_profile="${AA_AWS_PROFILE:-$key_profile}"')
        read = text.index("aws secretsmanager get-secret-value")
        self.assertLess(override, read)
        self.assertIn("aws sso login --sso-session", text)

    def test_ecsx_defaults(self):
        sh = (TOOLS / "ecs" / "ecsx.sh").read_text(encoding="utf-8")
        self.assertIn('"${ECSX_PROFILE:-${AA_AWS_PROFILE:-aa365-sso}}"', sh)
        local = (TOOLS / "ecs" / "ecsx_local.py").read_text(encoding="utf-8")
        self.assertIn('os.environ.get("ECSX_PROFILE") or os.environ.get("AA_AWS_PROFILE") or "aa365-sso"', local)

    def test_no_tool_in_this_lane_defaults_to_the_mfa_profile(self):
        for rel in ("github/apps.env", "github/as-app.sh", "github/ship_common.py", "github/ship_deploy.py",
                    "ecs/ecsx.sh", "ecs/ecsx_local.py", "linear/linear_api.py"):
            with self.subTest(file=rel):
                text = (TOOLS / rel).read_text(encoding="utf-8")
                self.assertNotRegex(text, r'(:-|= ?|, |get\([^)]*, )"?aa365-admin"?[)}\s]', rel)


if __name__ == "__main__":
    sys.exit(unittest.main())
