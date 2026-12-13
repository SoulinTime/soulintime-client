#!/usr/bin/env python3
"""Unit tests for the local media/manifest checks in verify_capture.py."""
import importlib.util
import json
import pathlib
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("verify_capture.py")
SPEC = importlib.util.spec_from_file_location("verify_capture", SCRIPT)
verify_capture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify_capture)


class VerifyCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        self.media_path = self.root / "capture.bin"
        self.manifest_path = self.root / "manifest.json"
        self.media = b"sample evidence bytes"
        self.media_path.write_bytes(self.media)

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self, **overrides):
        media = {
            "sha256": verify_capture.sha256(self.media),
            "size_bytes": len(self.media),
            "filename": "capture.bin",
        }
        media.update(overrides.pop("media", {}))
        manifest = {"schema": "sit-capture-manifest/0.1", "media": media}
        manifest.update(overrides)
        self.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    def test_valid_media_and_manifest(self):
        self.write_manifest()
        manifest_hash, media_hash = verify_capture.verify_capture(
            self.manifest_path, self.media_path
        )
        self.assertEqual(manifest_hash, verify_capture.sha256(self.manifest_path.read_bytes()))
        self.assertEqual(media_hash, verify_capture.sha256(self.media))

    def test_changed_media_is_rejected(self):
        self.write_manifest()
        self.media_path.write_bytes(self.media + b" changed")
        with self.assertRaisesRegex(ValueError, "media hash mismatch"):
            verify_capture.verify_capture(self.manifest_path, self.media_path)

    def test_changed_size_is_rejected(self):
        self.write_manifest(media={"size_bytes": len(self.media) + 1})
        with self.assertRaisesRegex(ValueError, "media size mismatch"):
            verify_capture.verify_capture(self.manifest_path, self.media_path)

    def test_unsupported_schema_is_rejected(self):
        self.write_manifest(schema="sit-capture-manifest/999")
        with self.assertRaisesRegex(ValueError, "unsupported manifest schema"):
            verify_capture.verify_capture(self.manifest_path, self.media_path)

    def test_malformed_hash_is_rejected(self):
        self.write_manifest(media={"sha256": "not-a-hash"})
        with self.assertRaisesRegex(ValueError, "64 lowercase hexadecimal"):
            verify_capture.verify_capture(self.manifest_path, self.media_path)

    def test_manifest_whitespace_changes_anchored_hash(self):
        self.write_manifest()
        first_hash, _ = verify_capture.verify_capture(self.manifest_path, self.media_path)
        self.manifest_path.write_bytes(self.manifest_path.read_bytes() + b" ")
        second_hash, _ = verify_capture.verify_capture(self.manifest_path, self.media_path)
        self.assertNotEqual(first_hash, second_hash)


if __name__ == "__main__":
    unittest.main()
