#!/usr/bin/env python3
"""Offline conformance tests for both reference statement verifiers."""
import base64
import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY_VERIFIER = ROOT / "verifier" / "verify_statement.py"
sys.path.insert(0, str(ROOT / "verifier"))
import verify_statement as py_verifier
JS_VERIFIER = ROOT / "verifier" / "verify_statement.mjs"
VECTORS = ROOT / "verifier" / "vectors"
RUNTIMES = [("python", [sys.executable, str(PY_VERIFIER)])]
if shutil.which("node"):
    RUNTIMES.append(("node", ["node", str(JS_VERIFIER)]))


def run_verifier(runtime, statement_path, key_path=None):
    _, command = runtime
    args = command + [str(statement_path)]
    if key_path is not None:
        args += ["--key", str(key_path)]
    return subprocess.run(args, capture_output=True, text=True, check=False)




def _b64u(value):
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _encode_point(point):
    z = py_verifier._inv(point[2])
    x = point[0] * z % py_verifier._p
    y = point[1] * z % py_verifier._p
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _sign_test_message(seed, message, public_override=None):
    digest = hashlib.sha512(seed).digest()
    scalar = int.from_bytes(digest[:32], "little")
    scalar &= (1 << 254) - 8
    scalar |= 1 << 254
    prefix = digest[32:]
    base_public = _encode_point(py_verifier._mul(scalar, py_verifier._ext(py_verifier._B)))
    public = public_override if public_override is not None else base_public
    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % py_verifier._L
    encoded_r = _encode_point(py_verifier._mul(r, py_verifier._ext(py_verifier._B)))
    challenge = int.from_bytes(hashlib.sha512(encoded_r + public + message).digest(), "little") % py_verifier._L
    s = (r + challenge * scalar) % py_verifier._L
    return public, encoded_r + s.to_bytes(32, "little")


def _write_custom_statement(directory, statement, public, signature):
    kid = hashlib.sha256(public).hexdigest()[:16]
    statement = copy.deepcopy(statement)
    statement["kid"] = kid
    statement["sig"] = _b64u(signature)
    key_path = Path(directory) / "custom-key.json"
    statement_path = Path(directory) / "custom.statement.json"
    key_path.write_text(json.dumps({"kid": kid, "public_key_b64u": _b64u(public)}), encoding="utf-8")
    statement_path.write_text(json.dumps(statement), encoding="utf-8")
    return statement_path, key_path, statement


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


    def test_custom_rfc8032_key_signature_passes_both_runtimes(self):
        original = json.loads((VECTORS / "valid.statement.json").read_text(encoding="utf-8"))
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        body = {key: value for key, value in original.items() if key != "sig"}
        public = _encode_point(py_verifier._mul(
            (int.from_bytes(hashlib.sha512(seed).digest()[:32], "little") & ((1 << 254) - 8)) | (1 << 254),
            py_verifier._ext(py_verifier._B),
        ))
        body["kid"] = hashlib.sha256(public).hexdigest()[:16]
        public, signature = _sign_test_message(seed, py_verifier.jcs(body).encode("utf-8"))
        self.assertEqual(public.hex(), "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        with tempfile.TemporaryDirectory() as directory:
            statement_path, key_path, _ = _write_custom_statement(directory, original, public, signature)
            for runtime in RUNTIMES:
                with self.subTest(runtime=runtime[0]):
                    result = run_verifier(runtime, statement_path, key_path)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_identity_and_order_two_public_keys_are_rejected_by_both_runtimes(self):
        original = json.loads((VECTORS / "valid.statement.json").read_text(encoding="utf-8"))
        identity_r = b"\x01" + bytes(31)
        forged = identity_r + bytes(32)  # R = identity, S = 0
        public_keys = {
            "identity": identity_r,
            "order-two": (2**255 - 20).to_bytes(32, "little"),
        }
        with tempfile.TemporaryDirectory() as directory:
            for label, public in public_keys.items():
                statement_path, key_path, _ = _write_custom_statement(directory, original, public, forged)
                for runtime in RUNTIMES:
                    with self.subTest(key=label, runtime=runtime[0]):
                        result = run_verifier(runtime, statement_path, key_path)
                        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_mixed_order_public_key_is_rejected_by_both_runtimes(self):
        original = json.loads((VECTORS / "valid.statement.json").read_text(encoding="utf-8"))
        order_two = (2**255 - 20).to_bytes(32, "little")
        torsion = py_verifier._decode(order_two)
        mixed = py_verifier._add(py_verifier._ext(py_verifier._B), torsion)
        mixed_public = _encode_point(mixed)
        body = {key: value for key, value in original.items() if key != "sig"}
        body["kid"] = hashlib.sha256(mixed_public).hexdigest()[:16]
        message = py_verifier.jcs(body).encode("utf-8")
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        public, signature = _sign_test_message(seed, message, public_override=mixed_public)
        with tempfile.TemporaryDirectory() as directory:
            statement_path, key_path, _ = _write_custom_statement(directory, original, public, signature)
            for runtime in RUNTIMES:
                with self.subTest(runtime=runtime[0]):
                    result = run_verifier(runtime, statement_path, key_path)
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_mixed_order_r_point_is_rejected_by_both_runtimes(self):
        original = json.loads((VECTORS / "valid.statement.json").read_text(encoding="utf-8"))
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        body = {key: value for key, value in original.items() if key != "sig"}
        public = _encode_point(py_verifier._mul(
            (int.from_bytes(hashlib.sha512(seed).digest()[:32], "little") & ((1 << 254) - 8)) | (1 << 254),
            py_verifier._ext(py_verifier._B),
        ))
        body["kid"] = hashlib.sha256(public).hexdigest()[:16]
        public, valid_signature = _sign_test_message(seed, py_verifier.jcs(body).encode("utf-8"))
        R = py_verifier._decode(valid_signature[:32])
        torsion = py_verifier._decode((2**255 - 20).to_bytes(32, "little"))
        mixed_R = py_verifier._add(py_verifier._ext(R), torsion)
        forged_signature = _encode_point(mixed_R) + valid_signature[32:]
        with tempfile.TemporaryDirectory() as directory:
            statement_path, key_path, _ = _write_custom_statement(directory, original, public, forged_signature)
            for runtime in RUNTIMES:
                with self.subTest(runtime=runtime[0]):
                    result = run_verifier(runtime, statement_path, key_path)
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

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
