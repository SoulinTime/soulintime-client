"""Regression tests for the dependency-free SoulInTime statement verifier.

Run from the repository root:
    python3 -m unittest verifier.test_verify_statement
"""
import unittest

from verifier.verify_statement import _pure_verify, _decode, _add, _ext, _B, _inv, _p


class PureEd25519VerificationTests(unittest.TestCase):
    def test_rfc8032_valid_signature_still_verifies(self):
        public = bytes.fromhex(
            "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
        )
        signature = bytes.fromhex(
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555"
            "fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
        )
        self.assertTrue(_pure_verify(public, b"", signature))

    def test_identity_public_key_forgery_is_rejected(self):
        identity = b"\x01" + bytes(31)
        forged = identity + bytes(32)  # R = identity, S = 0
        self.assertFalse(_pure_verify(identity, b"any message", forged))

    def test_order_two_public_key_forgery_is_rejected(self):
        # Edwards point (x=0, y=-1 mod p), encoded little-endian.
        order_two = (2**255 - 20).to_bytes(32, "little")
        forged = b"\x01" + bytes(31) + bytes(32)
        self.assertFalse(_pure_verify(order_two, b"any message", forged))

    def test_mixed_order_public_key_is_rejected(self):
        # Add an order-two torsion point to the prime-order base point.
        # The result is neither small-order nor in the prime-order subgroup.
        order_two = (2**255 - 20).to_bytes(32, "little")
        torsion = _decode(order_two)
        mixed = _add(_ext(_B), torsion)
        z = _inv(mixed[2])
        x = mixed[0] * z % _p
        y = mixed[1] * z % _p
        mixed_order_public = (y | ((x & 1) << 255)).to_bytes(32, "little")
        forged = b"\\x01" + bytes(31) + bytes(32)
        self.assertFalse(_pure_verify(mixed_order_public, b"mixed-order forgery", forged))


if __name__ == "__main__":
    unittest.main()
