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
        changed["metadata"] = dict(changed["metadata"], source_watermark="2026-12-16T12:01:00Z")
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

    def test_proof_shape_and_direction_are_strict(self):
        manifest = build_manifest(selection())
        proof = copy.deepcopy(manifest["proofs"][1])
        leaf = {"type": "record", **manifest["records"][0]}
        path = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
        self.assertTrue(verify_inclusion(leaf, path, manifest["root_sha256"]))
        path["siblings"][0]["side"] = "left"
        self.assertFalse(verify_inclusion(leaf, path, manifest["root_sha256"]))
        path["siblings"][0]["side"] = "right"
        path["extra"] = True
        self.assertFalse(verify_inclusion(leaf, path, manifest["root_sha256"]))

    def test_empty_or_oversized_batch_is_rejected(self):
        empty = selection()
        empty["records"] = []
        with self.assertRaisesRegex(ValueError, "1 to"):
            build_manifest(empty)


if __name__ == "__main__":
    unittest.main()
