"""Run: python3 -m unittest discover -s tools/ops -p 'test_dsar_cis_dry_run.py' (from the repo root).

tools/ops/dsar_cis_dry_run.py on a fake pool and a fake job registry: only a traveller DRY RUN is enqueued, a bad hash
or an apply-shaped payload enqueues nothing, the printed lines never hold the subject hash or the salt, and the exit
code follows the job. Invented values only (the hash is the sha256 of an invented string).
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsar_cis_dry_run as d  # noqa: E402
from pg_fakes import check_args  # noqa: E402

H = hashlib.sha256(b"invented-traveller-for-a-unit-test").hexdigest()
SALT = hashlib.sha256(b"invented-salt").hexdigest()
FINGERPRINT = hashlib.sha256(b"invented-fingerprint").hexdigest()
JOB_ID = "00000000-0000-4000-8000-0000000000a1"
ROWS = [{"table": "shared.notifications:payload", "action": "delete", "rows": 0, "ids": []}]


class FakePool:
    def __init__(self, rows):
        self.rows = list(rows)
        self.queries = []

    async def fetchrow(self, sql, *args):
        check_args(sql, args)  # like asyncpg (AA-1425)
        self.queries.append((sql, args))
        return self.rows.pop(0) if self.rows else None


class Registry:
    def __init__(self):
        self.calls = []

    async def enqueue(self, pool, kind, payload, **kw):
        self.calls.append((kind, dict(payload), kw))
        return JOB_ID, True


def passthrough(p):
    return dict(p)


async def no_sleep(_s):
    return None


def finished(status="succeeded", blocked=False, **extra):
    result = {"mode": "dry_run", "subject_salt": SALT, "email_sha256": H, "blocked": blocked,
              "fingerprint": FINGERPRINT, "fingerprint_version": 2, "rows": ROWS}
    result.update(extra)
    return {"status": status, "result": json.dumps(result)}


def go(pool, env, validate=passthrough):
    reg, lines = Registry(), []
    code = asyncio.run(d.run(pool, env, kind="data_erasure", validate=validate, enqueue=reg.enqueue,
                             out=lines.append, sleep=no_sleep))
    return code, reg, lines


class DsarCisDryRunTest(unittest.TestCase):
    def test_dry_run_enqueued_and_projection_printed(self):
        pool = FakePool([{"status": "running", "result": None}, finished()])
        code, reg, lines = go(pool, {"EMAIL_SHA256": H.upper() + " "})
        self.assertEqual(code, 0)
        self.assertEqual(len(reg.calls), 1)
        kind, payload, kw = reg.calls[0]
        self.assertEqual(kind, "data_erasure")
        self.assertEqual(payload, {"subject": "traveller", "mode": "dry_run", "email_sha256": H})
        self.assertEqual(kw, {"created_by": d.DEFAULT_CREATED_BY})
        self.assertEqual(json.loads(lines[0])["enqueued"], JOB_ID)
        view = json.loads(lines[-1])
        self.assertEqual(view, {"id": JOB_ID, "status": "succeeded", "blocked": False,
                                "fingerprint": FINGERPRINT, "fingerprint_version": 2, "rows": ROWS})
        self.assertEqual(len(pool.queries), 2)

    def test_never_prints_hash_or_salt(self):
        pool = FakePool([finished()])
        _, _, lines = go(pool, {"EMAIL_SHA256": H})
        text = "\n".join(lines)
        self.assertNotIn(H, text)
        self.assertNotIn(SALT, text)
        self.assertNotIn("subject_salt", text)
        self.assertNotIn("email_sha256", text)

    def test_hash_inside_a_projected_key_is_refused(self):
        rows = [{"table": "shared.job:payload", "action": "redact", "rows": 1, "ids": [H]}]
        pool = FakePool([finished(rows=rows)])
        code, _, lines = go(pool, {"EMAIL_SHA256": H})
        self.assertEqual(code, 1)
        self.assertNotIn(H, "\n".join(lines))
        self.assertIn("refused to print", lines[-1])

    def test_bad_hash_enqueues_nothing_and_is_not_echoed(self):
        for bad in ("someone@example.invalid", H[:63], "", "g" * 64):
            with self.subTest(bad=bad):
                code, reg, lines = go(FakePool([]), {"EMAIL_SHA256": bad})
                self.assertEqual(code, 2)
                self.assertEqual(reg.calls, [])
                if bad:
                    self.assertNotIn(bad, "\n".join(lines))

    def test_apply_shaped_payload_is_refused(self):
        def to_apply(p):
            q = dict(p)
            q["mode"] = "apply"
            return q

        def with_approval(p):
            q = dict(p)
            q["approved_fingerprint"] = FINGERPRINT
            return q

        for validate in (to_apply, with_approval):
            with self.subTest(validate=validate.__name__):
                code, reg, _ = go(FakePool([]), {"EMAIL_SHA256": H}, validate=validate)
                self.assertEqual(code, 2)
                self.assertEqual(reg.calls, [])

    def test_validation_error_from_the_job_enqueues_nothing(self):
        def refuse(_p):
            raise d.InputError("subject must be one of ['tenant', 'traveller']")

        code, reg, _ = go(FakePool([]), {"EMAIL_SHA256": H}, validate=refuse)
        self.assertEqual(code, 2)
        self.assertEqual(reg.calls, [])

    def test_verify_flag(self):
        pool = FakePool([finished(hash_stripped=True)])
        code, reg, lines = go(pool, {"EMAIL_SHA256": H, "VERIFY": "true", "CREATED_BY": "admin:invented"})
        self.assertEqual(code, 0)
        _, payload, kw = reg.calls[0]
        self.assertIs(payload["verify"], True)
        self.assertEqual(payload["mode"], "dry_run")
        self.assertEqual(kw["created_by"], "admin:invented")
        self.assertIs(json.loads(lines[-1])["hash_stripped"], True)

    def test_exit_code_follows_the_job(self):
        cases = [(finished(status="failed"), 1), (finished(blocked=True), 1), (finished(), 0)]
        for row, want in cases:
            with self.subTest(status=row["status"], want=want):
                code, _, _ = go(FakePool([row]), {"EMAIL_SHA256": H})
                self.assertEqual(code, want)

    def test_timeout_is_exit_1(self):
        pool = FakePool([{"status": "running", "result": None}] * 3)
        code, _, lines = go(pool, {"EMAIL_SHA256": H, "POLLS": "3"})
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(lines[-1])["status"], "running")
        self.assertEqual(len(pool.queries), 3)


if __name__ == "__main__":
    unittest.main()
