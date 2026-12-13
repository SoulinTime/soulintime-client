#!/usr/bin/env python3
"""Offline conformance tests for both reference statement verifiers."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY_VERIFIER = ROOT / "verifier" / "verify_statement.py"
JS_VERIFIER = ROOT / "verifier" / "verify_statement.mjs"
VECTORS = ROOT / "verifier" / "vectors"
RUNTIMES = [("python", [sys.executable, str(PY_VERIFIER)])]
if shutil.which("node"):
    RUNTIMES.append(("node", ["node", str(JS_VERIFIER)]))


def run_verifier(runtime, statement_path):
    _, command = runtime
    return subprocess.run(command + [str(statement_path)], capture_output=True, text=True, check=False)


class OfflineVerifierTests(unittest.TestCase):
    def test_valid_vector_passes(self):
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime[0]):
                result = run_verifier(runtime, VECTORS / "valid.statement.json")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("all checks passed", result.stdout)

    def test_signed_refusal_verifies_but_is_not_citable(self):
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime[0]):
                result = run_verifier(runtime, VECTORS / "refused.statement.json")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("Do not cite a block", result.stdout)

    def test_tampered_vector_fails(self):
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime[0]):
                result = run_verifier(runtime, VECTORS / "tampered.statement.json")
                self.assertNotEqual(result.returncode, 0)

    def test_wrong_key_vector_fails(self):
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime[0]):
                result = run_verifier(runtime, VECTORS / "wrong-key.statement.json")
                self.assertNotEqual(result.returncode, 0)

    def test_malformed_signed_fields_fail_before_signature_check(self):
        original = json.loads((VECTORS / "valid.statement.json").read_text(encoding="utf-8"))
        mutations = {
            "invalid calendar date": {"issued_at": "2026-02-31T10:00:00Z"},
            "non-UTC timestamp": {"issued_at": "2026-11-22T15:43:53+00:00"},
            "empty issuer": {"issuer": ""},
            "non-string issuer": {"issuer": []},
            "malformed key id": {"kid": "not-a-key-id"},
            "malformed signature": {"sig": "not-base64url"},
            "unsafe block height": {"block_height": 2**53},
            "unknown field": {"unrecognized": True},
        }
        with tempfile.TemporaryDirectory() as directory:
            for label, mutation in mutations.items():
                statement = copy.deepcopy(original)
                statement.update(mutation)
                path = Path(directory) / (label.replace(" ", "-") + ".json")
                path.write_text(json.dumps(statement), encoding="utf-8")
                for runtime in RUNTIMES:
                    with self.subTest(case=label, runtime=runtime[0]):
                        result = run_verifier(runtime, path)
                        self.assertNotEqual(result.returncode, 0)
                        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
