#!/usr/bin/env python3
"""Verify a SoulInTime browser-capture package without network access.

Checks that the retained media matches the SHA-256 in the exact manifest bytes,
then delegates signed-statement and OpenTimestamps checks to verify_statement.py.
This verifies integrity and the timestamp proof, not the truth of capture claims.
"""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

HEX = set("0123456789abcdef")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_capture(manifest_path: pathlib.Path, media_path: pathlib.Path):
    manifest_bytes = manifest_path.read_bytes()
    manifest_hash = sha256(manifest_bytes)
    try:
        manifest = json.loads(manifest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"manifest is not valid UTF-8 JSON: {exc}") from exc

    if not isinstance(manifest, dict) or manifest.get("schema") != "sit-capture-manifest/0.1":
        raise ValueError("unsupported manifest schema")
    media = manifest.get("media")
    if not isinstance(media, dict):
        raise ValueError("manifest.media is missing")
    expected = media.get("sha256")
    if not isinstance(expected, str) or len(expected) != 64 or any(c not in HEX for c in expected):
        raise ValueError("manifest.media.sha256 must be 64 lowercase hexadecimal characters")

    media_bytes = media_path.read_bytes()
    actual = sha256(media_bytes)
    if actual != expected:
        raise ValueError(f"media hash mismatch: expected {expected}, got {actual}")
    if "size_bytes" in media and media["size_bytes"] != len(media_bytes):
        raise ValueError(f"media size mismatch: expected {media['size_bytes']}, got {len(media_bytes)}")
    return manifest_hash, actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=pathlib.Path)
    parser.add_argument("media", type=pathlib.Path)
    parser.add_argument("--statement", type=pathlib.Path, required=True,
                        help="downloaded signed sit-statement/0.1 JSON")
    parser.add_argument("--ots", type=pathlib.Path, required=True,
                        help="downloaded OpenTimestamps proof")
    parser.add_argument("--statement-verifier", type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parents[2] / "verifier" / "verify_statement.py")
    args = parser.parse_args()

    try:
        manifest_hash, media_hash = verify_capture(args.manifest, args.media)
    except (OSError, ValueError) as exc:
        print(f"FAIL capture package: {exc}")
        print("RESULT: FAILED")
        return 1

    print(f"PASS media SHA-256 = {media_hash}")
    print(f"PASS exact manifest SHA-256 = {manifest_hash}")
    command = [sys.executable, str(args.statement_verifier), str(args.statement),
               "--hash", manifest_hash, "--ots", str(args.ots)]
    result = subprocess.run(command, check=False)
    if result.returncode != 0:
        print("RESULT: FAILED")
        return result.returncode or 1
    print("PASS capture manifest is bound to the verified SoulInTime statement.")
    print("This does not prove who operated the camera, when the device clock was correct,")
    print("whether GPS was accurate, or whether the depicted event is true.")
    print("RESULT: all capture-package checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
