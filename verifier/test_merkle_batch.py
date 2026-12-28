import copy
import hashlib
import unittest

from merkle_batch import build_manifest, verify_inclusion, verify_manifest


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def selection():
    return {
        "metadata": {
            "batch_id": "batch:001",
            "source_id": "source:ops",
            "sequence_start": 10,
            "sequence_end": 15,
            "created_at": "2026-12-16T12:00:00Z",
            "source_watermark": "2026-12-16T11:59:00Z",
        },
        "records": [
            {"record_id": "record:c", "record_version": "v1", "sequence": 14, "sha256": digest("c")},
            {"record_id": "record:a", "record_version": "v2", "sequence": 10, "sha256": digest("a")},
            {"record_id": "record:b", "record_version": "v1", "sequence": 12, "sha256": digest("b")},
        ],
    }


class MerkleBatchTests(unittest.TestCase):
    def test_root_matches_institution_cross_repository_v1_vector(self):
        manifest = build_manifest(selection())
        self.assertEqual(
            manifest["root_sha256"],
            "35fd3438453c2828173812f351f7a4b7072dc1ec7a1c04813171ae24ca107f58",
        )

    def test_build_is_deterministic_independent_of_input_order(self):
        first = build_manifest(selection())
        second_selection = selection()
        second_selection["records"].reverse()
        second = build_manifest(second_selection)
        self.assertEqual(first["root_sha256"], second["root_sha256"])
        self.assertEqual(first, second)

    def test_metadata_is_committed_into_root(self):
        first = build_manifest(selection())
        changed = selection()
        changed["metadata"] = dict(changed["metadata"], source_watermark="2026-12-16T11:58:00Z")
        self.assertNotEqual(first["root_sha256"], build_manifest(changed)["root_sha256"])

    def test_sequence_gaps_are_explicit_and_committed(self):
        manifest = build_manifest(selection())
        self.assertEqual(manifest["metadata"]["missing_ranges"], [[11, 11], [13, 13], [15, 15]])
        self.assertEqual(manifest["metadata"]["record_count"], 3)

    def test_every_record_and_metadata_leaf_has_a_valid_inclusion_proof(self):
        manifest = build_manifest(selection())
        leaves = [manifest["metadata"]] + [{"type": "record", **item} for item in manifest["records"]]
        for index, leaf in enumerate(leaves):
            proof = manifest["proofs"][index]
            path = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
            self.assertTrue(verify_inclusion(leaf, path, manifest["root_sha256"]))

    def test_odd_leaf_duplicate_last_rule_is_verified(self):
        data = selection()
        data["records"].append({"record_id": "record:d", "record_version": "v1", "sequence": 15, "sha256": digest("d")})
        manifest = build_manifest(data)
        self.assertEqual(manifest["leaf_count"], 5)
        last = manifest["records"][-1]
        leaf = {"type": "record", **last}
        proof = manifest["proofs"][-1]
        path = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
        self.assertTrue(verify_inclusion(leaf, path, manifest["root_sha256"]))
        changed = copy.deepcopy(proof)
        changed["siblings"][-1]["sha256"] = "0" * 64
        self.assertFalse(verify_inclusion(leaf, {key: changed[key] for key in ("leaf_index", "leaf_count", "siblings")}, manifest["root_sha256"]))

    def test_tampered_record_metadata_root_or_proof_is_rejected(self):
        manifest = build_manifest(selection())
        self.assertTrue(verify_manifest(manifest)[0])
        for mutation in ("record", "metadata", "root", "proof"):
            changed = copy.deepcopy(manifest)
            if mutation == "record":
                changed["records"][0]["sha256"] = "0" * 64
            elif mutation == "metadata":
                changed["metadata"]["source_id"] = "source:other"
            elif mutation == "root":
                changed["root_sha256"] = "0" * 64
            else:
                changed["proofs"][1]["siblings"][0]["sha256"] = "0" * 64
            with self.subTest(mutation=mutation):
                self.assertFalse(verify_manifest(changed)[0])

    def test_record_proof_fails_for_changed_leaf(self):
        manifest = build_manifest(selection())
        record = dict(manifest["records"][0], sha256="0" * 64)
        leaf = {"type": "record", **record}
        proof = manifest["proofs"][1]
        self.assertFalse(verify_inclusion(leaf, {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}, manifest["root_sha256"]))

    def test_duplicate_sequence_and_duplicate_record_version_are_rejected(self):
        duplicate_sequence = selection()
        duplicate_sequence["records"].append({"record_id": "record:d", "record_version": "v1", "sequence": 12, "sha256": digest("d")})
        with self.assertRaisesRegex(ValueError, "sequences must be unique"):
            build_manifest(duplicate_sequence)
        duplicate_version = selection()
        duplicate_version["records"].append({"record_id": "record:a", "record_version": "v2", "sequence": 11, "sha256": digest("x")})
        with self.assertRaisesRegex(ValueError, "pairs must be unique"):
            build_manifest(duplicate_version)

    def test_unknown_fields_invalid_ids_and_invalid_sequence_types_are_rejected(self):
        unknown = selection()
        unknown["metadata"] = dict(unknown["metadata"], customer_email="not-allowed")
        with self.assertRaisesRegex(ValueError, "metadata fields"):
            build_manifest(unknown)
        bad_id = selection()
        bad_id["records"][0]["record_id"] = "customer name"
        with self.assertRaisesRegex(ValueError, "opaque ASCII identifier"):
            build_manifest(bad_id)
        bad_sequence = selection()
        bad_sequence["records"][0]["sequence"] = True
        with self.assertRaisesRegex(ValueError, "safe integer"):
            build_manifest(bad_sequence)


    def test_one_record_batch_has_two_provable_leaves(self):
        data = selection()
        data["records"] = [data["records"][0]]
        manifest = build_manifest(data)
        self.assertEqual(manifest["leaf_count"], 2)
        self.assertTrue(verify_manifest(manifest)[0])

    def test_source_watermark_cannot_follow_batch_creation(self):
        data = selection()
        data["metadata"] = dict(data["metadata"], source_watermark="2026-12-17T00:00:00Z")
        with self.assertRaisesRegex(ValueError, "must not follow created_at"):
            build_manifest(data)

    def test_inclusion_verifier_rejects_nonstandard_numeric_constants(self):
        proof = {"leaf_index": 0, "leaf_count": 1, "siblings": []}
        for invalid in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=invalid):
                self.assertFalse(verify_inclusion({"value": invalid}, proof, "0" * 64))

    def test_inclusion_verifier_rejects_values_outside_canonical_subset(self):
        proof = {"leaf_index": 0, "leaf_count": 1, "siblings": []}
        invalid_leaves = (
            {"value": 1.0},
            {"value": True},
            {"value": None},
            {"value": "café"},
            {1: "non-string-key"},
            {"value": 2**53},
        )
        for leaf in invalid_leaves:
            with self.subTest(leaf=leaf):
                self.assertFalse(verify_inclusion(leaf, proof, "0" * 64))

    def test_canonical_subset_accepts_ascii_strings_and_safe_integers(self):
        from merkle_batch import _canonical
        self.assertEqual(
            _canonical({"label": "proof-1", "sequence": 9007199254740991}),
            b'{"label":"proof-1","sequence":9007199254740991}',
        )

    def test_manifest_verifier_rejects_excessively_nested_unknown_metadata_without_traceback(self):
        manifest = build_manifest(selection())
        nested = 0
        for _ in range(2000):
            nested = [nested]
        manifest["metadata"]["unexpected"] = nested
        valid, message = verify_manifest(manifest)
        self.assertFalse(valid)
        self.assertIn("invalid manifest", message)

    def test_inclusion_verifier_rejects_excessively_nested_leaf_without_traceback(self):
        leaf = 0
        for _ in range(2000):
            leaf = [leaf]
        proof = {"leaf_index": 0, "leaf_count": 1, "siblings": []}
        self.assertFalse(verify_inclusion(leaf, proof, "0" * 64))

    def test_proof_shape_and_direction_are_strict(self):
        manifest = build_manifest(selection())
        proof = copy.deepcopy(manifest["proofs"][1])
        leaf = {"type": "record", **manifest["records"][0]}
        path = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
        self.assertTrue(verify_inclusion(leaf, path, manifest["root_sha256"]))
        path["siblings"][0]["side"] = "right"
        self.assertFalse(verify_inclusion(leaf, path, manifest["root_sha256"]))
        path["siblings"][0]["side"] = "left"
        path["extra"] = True
        self.assertFalse(verify_inclusion(leaf, path, manifest["root_sha256"]))

    def test_empty_or_oversized_batch_is_rejected(self):
        empty = selection()
        empty["records"] = []
        with self.assertRaisesRegex(ValueError, "1 to"):
            build_manifest(empty)


    def test_all_tree_shapes_from_one_through_seventeen_records(self):
        for count in range(1, 18):
            with self.subTest(record_count=count):
                data = selection()
                data["metadata"] = dict(
                    data["metadata"],
                    sequence_start=1,
                    sequence_end=count,
                    batch_id="batch:shape:" + str(count),
                )
                data["records"] = [
                    {
                        "record_id": "record:" + str(index),
                        "record_version": "v1",
                        "sequence": index,
                        "sha256": digest("record-" + str(index)),
                    }
                    for index in range(1, count + 1)
                ]
                manifest = build_manifest(data)
                self.assertEqual(manifest["leaf_count"], count + 1)
                self.assertTrue(verify_manifest(manifest)[0])
                leaves = [manifest["metadata"]] + [
                    {"type": "record", **record} for record in manifest["records"]
                ]
                for index, leaf in enumerate(leaves):
                    proof = manifest["proofs"][index]
                    path = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
                    self.assertTrue(verify_inclusion(leaf, path, manifest["root_sha256"]))

    def test_inclusion_proof_rejects_wrong_index_width_and_malformed_sibling(self):
        manifest = build_manifest(selection())
        leaf = {"type": "record", **manifest["records"][0]}
        proof = manifest["proofs"][1]
        base = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
        for mutate in (
            lambda p: p.update(leaf_index=True),
            lambda p: p.update(leaf_index=p["leaf_count"]),
            lambda p: p.update(leaf_count=True),
            lambda p: p.update(leaf_count=10002),
            lambda p: p.update(siblings="not-an-array"),
            lambda p: p["siblings"][0].update(sha256="A" * 64),
            lambda p: p["siblings"][0].update(side="middle"),
            lambda p: p["siblings"][0].update(extra=True),
        ):
            changed = copy.deepcopy(base)
            mutate(changed)
            self.assertFalse(verify_inclusion(leaf, changed, manifest["root_sha256"]))

    def test_opaque_identifiers_reject_unicode_whitespace_and_path_material(self):
        for invalid in ("naïve", "customer name", "../record", "record/name", " "):
            with self.subTest(identifier=invalid):
                data = selection()
                data["records"][0]["record_id"] = invalid
                with self.assertRaises(ValueError):
                    build_manifest(data)

    def test_digest_requires_lowercase_fixed_width_hex(self):
        for invalid in ("A" * 64, "0" * 63, "g" * 64, None):
            with self.subTest(digest=invalid):
                data = selection()
                data["records"][0]["sha256"] = invalid
                with self.assertRaisesRegex(ValueError, "64 lowercase hexadecimal"):
                    build_manifest(data)

    def test_calendar_invalid_timestamps_are_rejected(self):
        for field, value in (
            ("created_at", "2026-02-30T12:00:00Z"),
            ("created_at", "2026-12-16T12:00:00+00:00"),
            ("source_watermark", "2026-13-01T00:00:00Z"),
        ):
            with self.subTest(field=field, value=value):
                data = selection()
                data["metadata"] = dict(data["metadata"], **{field: value})
                with self.assertRaises(ValueError):
                    build_manifest(data)

    def test_maximum_record_limit_is_enforced_before_tree_construction(self):
        data = selection()
        data["metadata"] = dict(data["metadata"], sequence_start=1, sequence_end=10001)
        data["records"] = [
            {
                "record_id": "r:" + str(index),
                "record_version": "v1",
                "sequence": index,
                "sha256": digest("r:" + str(index)),
            }
            for index in range(1, 10002)
        ]
        with self.assertRaisesRegex(ValueError, "1 to 10000"):
            build_manifest(data)


    def test_cli_build_and_verify_round_trip(self):
        import json
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "selection.json"
            manifest = root / "manifest.json"
            source.write_text(json.dumps(selection()), encoding="utf-8")
            build = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("merkle_batch.py")),
                 "build", str(source), "--output", str(manifest)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(build.returncode, 0, build.stderr)
            built = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(built["schema"], "sit-merkle-batch/1")
            verify = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("merkle_batch.py")),
                 "verify", str(manifest)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(verify.returncode, 0, verify.stderr)
            self.assertIn(built["root_sha256"], verify.stdout)

    def test_cli_rejects_malformed_json_without_traceback(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            malformed = Path(directory) / "bad.json"
            output = Path(directory) / "manifest.json"
            malformed.write_text("{not-json", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("merkle_batch.py")),
                 "build", str(malformed), "--output", str(output)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(output.exists())


    def test_cli_rejects_duplicate_keys_and_nonstandard_constants(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        script = Path(__file__).with_name("merkle_batch.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "manifest.json"
            invalid_inputs = (
                '{"metadata":{"batch_id":"batch:001","batch_id":"batch:evil"}}',
                '{"metadata":{"sequence_start":NaN},"records":[]}',
            )
            for index, payload in enumerate(invalid_inputs):
                with self.subTest(index=index):
                    source = root / ("invalid-" + str(index) + ".json")
                    source.write_text(payload, encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(script), "build", str(source), "--output", str(output)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("invalid input or manifest", result.stderr)
                    self.assertFalse(output.exists())

    def test_cli_verify_rejects_duplicate_manifest_keys(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "manifest.json"
            manifest.write_text('{"schema":"sit-merkle-batch/1","schema":"other"}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("merkle_batch.py")),
                 "verify", str(manifest)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("invalid input or manifest", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_cli_rejects_excessively_nested_json_without_traceback(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "deep.json"
            source.write_text("[" * 2000 + "0" + "]" * 2000, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("merkle_batch.py")),
                 "build", str(source), "--output", str(Path(directory) / "out.json")],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("invalid input or manifest", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
