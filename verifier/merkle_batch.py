#!/usr/bin/env python3
"""Deterministic, offline Merkle batch manifests for SoulInTime continuity proofs.

This module creates portable inclusion proofs. It never contacts SoulInTime,
Bitcoin, a wallet, or a network service.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from strict_json import strict_json_loads

SCHEMA = "sit-merkle-batch/1"
MAX_RECORDS = 10000
ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
HEX_RE = re.compile(r"^[0-9a-f]{64}$")
UTC_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")


def _canonical(value):
    # Enforce the declared cross-language subset at every public hashing boundary.
    # Python's JSON encoder accepts values (floats, non-ASCII strings, non-string
    # keys, booleans and null) that this format deliberately does not standardize.
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str) or not key.isascii():
                    raise ValueError("canonical object keys must be ASCII strings")
                pending.append(child)
        elif isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, str):
            if not item.isascii():
                raise ValueError("canonical strings must be ASCII")
        elif isinstance(item, int) and not isinstance(item, bool):
            if not -(2**53 - 1) <= item <= 2**53 - 1:
                raise ValueError("canonical integers must be JavaScript safe integers")
        else:
            raise ValueError("value is outside the sit-merkle-batch canonical subset")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _digest(data):
    return hashlib.sha256(data).digest()


def _valid_time(value, field):
    if not isinstance(value, str) or not UTC_RE.fullmatch(value):
        raise ValueError(field + " must be UTC ISO-8601 with whole seconds and Z")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise ValueError(field + " is not a valid UTC timestamp") from None


def _valid_id(value, field):
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise ValueError(field + " must be a bounded opaque ASCII identifier")


def _positive_integer(value, field):
    if not isinstance(value, int) or isinstance(value, bool) or not 0 < value < 2**53:
        raise ValueError(field + " must be a positive safe integer")


def _missing_ranges(start, end, sequences):
    missing = []
    cursor = start
    for sequence in sequences:
        if sequence > cursor:
            missing.append([cursor, sequence - 1])
        cursor = sequence + 1
    if cursor <= end:
        missing.append([cursor, end])
    return missing


def _leaf_hash(leaf):
    return _digest(b"\x00" + _canonical(leaf))


def _parent_hash(left, right):
    return _digest(b"\x01" + left + right)


def _levels(leaves):
    levels = [[_leaf_hash(item) for item in leaves]]
    while len(levels[-1]) > 1:
        current = levels[-1]
        next_level = []
        for index in range(0, len(current), 2):
            left = current[index]
            right = current[index + 1] if index + 1 < len(current) else left
            next_level.append(_parent_hash(left, right))
        levels.append(next_level)
    return levels


def _proof(levels, leaf_index):
    siblings = []
    index = leaf_index
    for level in levels[:-1]:
        if index % 2:
            sibling = level[index - 1]
            side = "left"
        elif index + 1 < len(level):
            sibling = level[index + 1]
            side = "right"
        else:
            sibling = level[index]
            side = "right"
        siblings.append({"side": side, "sha256": sibling.hex()})
        index //= 2
    return {"leaf_index": leaf_index, "leaf_count": len(levels[0]), "siblings": siblings}


def build_manifest(selection):
    """Build a deterministic manifest and an inclusion proof for every leaf."""
    if not isinstance(selection, dict) or set(selection) != {"metadata", "records"}:
        raise ValueError("selection must contain exactly metadata and records")
    metadata = selection["metadata"]
    required_meta = {"batch_id", "source_id", "sequence_start", "sequence_end", "created_at", "source_watermark"}
    if not isinstance(metadata, dict) or set(metadata) != required_meta:
        raise ValueError("metadata fields do not match sit-merkle-batch/1")
    _valid_id(metadata["batch_id"], "batch_id")
    _valid_id(metadata["source_id"], "source_id")
    _positive_integer(metadata["sequence_start"], "sequence_start")
    _positive_integer(metadata["sequence_end"], "sequence_end")
    if metadata["sequence_start"] > metadata["sequence_end"]:
        raise ValueError("sequence_start must not exceed sequence_end")
    created_at = _valid_time(metadata["created_at"], "created_at")
    source_watermark = _valid_time(metadata["source_watermark"], "source_watermark")
    if source_watermark > created_at:
        raise ValueError("source_watermark must not follow created_at")

    records = selection["records"]
    if not isinstance(records, list) or not 1 <= len(records) <= MAX_RECORDS:
        raise ValueError("records must contain 1 to " + str(MAX_RECORDS) + " items")
    normalized = []
    seen_sequences = set()
    seen_versions = set()
    required_record = {"record_id", "record_version", "sequence", "sha256"}
    for item in records:
        if not isinstance(item, dict) or set(item) != required_record:
            raise ValueError("each record must contain exactly record_id, record_version, sequence and sha256")
        _valid_id(item["record_id"], "record_id")
        _valid_id(item["record_version"], "record_version")
        _positive_integer(item["sequence"], "sequence")
        if item["sequence"] < metadata["sequence_start"] or item["sequence"] > metadata["sequence_end"]:
            raise ValueError("record sequence is outside the declared batch range")
        if not isinstance(item["sha256"], str) or not HEX_RE.fullmatch(item["sha256"]):
            raise ValueError("record sha256 must be 64 lowercase hexadecimal characters")
        if item["sequence"] in seen_sequences:
            raise ValueError("record sequences must be unique")
        version_key = (item["record_id"], item["record_version"])
        if version_key in seen_versions:
            raise ValueError("record_id and record_version pairs must be unique")
        seen_sequences.add(item["sequence"])
        seen_versions.add(version_key)
        normalized.append(dict(item))

    normalized.sort(key=lambda item: (item["sequence"], item["record_id"], item["record_version"]))
    sequences = [item["sequence"] for item in normalized]
    gaps = _missing_ranges(metadata["sequence_start"], metadata["sequence_end"], sequences)
    committed_metadata = {
        "type": "metadata",
        "schema": SCHEMA,
        **metadata,
        "record_count": len(normalized),
        "missing_ranges": gaps,
    }
    leaves = [committed_metadata] + [{"type": "record", **item} for item in normalized]
    tree = _levels(leaves)
    root = tree[-1][0].hex()
    proofs = [{"leaf": "metadata", **_proof(tree, 0)}]
    for index, record in enumerate(normalized, start=1):
        proofs.append({
            "leaf": record["record_id"] + "@" + record["record_version"],
            **_proof(tree, index),
        })
    return {
        "schema": SCHEMA,
        "algorithm": "sha256",
        "canonicalization": "jcs-ascii-subset-v1",
        "leaf_prefix_hex": "00",
        "node_prefix_hex": "01",
        "odd_leaf_rule": "duplicate-last",
        "metadata": committed_metadata,
        "records": normalized,
        "leaf_count": len(leaves),
        "root_sha256": root,
        "proofs": proofs,
    }


def verify_inclusion(leaf, proof, expected_root):
    """Verify one metadata or record leaf against a supplied root and path."""
    if not isinstance(expected_root, str) or not HEX_RE.fullmatch(expected_root):
        return False
    if not isinstance(proof, dict) or set(proof) != {"leaf_index", "leaf_count", "siblings"}:
        return False
    index, width, siblings = proof["leaf_index"], proof["leaf_count"], proof["siblings"]
    if (not isinstance(index, int) or isinstance(index, bool)
            or not isinstance(width, int) or isinstance(width, bool)
            or width < 1 or width > MAX_RECORDS + 1
            or not 0 <= index < width or not isinstance(siblings, list)):
        return False
    expected_depth = 0
    remaining = width
    while remaining > 1:
        expected_depth += 1
        remaining = (remaining + 1) // 2
    if len(siblings) != expected_depth:
        return False
    try:
        current = _leaf_hash(leaf)
    except (TypeError, ValueError, RecursionError):
        # Public verifier entry point: malformed/deep caller-supplied leaves must fail closed.
        return False
    for sibling in siblings:
        if not isinstance(sibling, dict) or set(sibling) != {"side", "sha256"}:
            return False
        digest = sibling["sha256"]
        if not isinstance(digest, str) or not HEX_RE.fullmatch(digest):
            return False
        sibling_bytes = bytes.fromhex(digest)
        if index % 2:
            if sibling["side"] != "left":
                return False
            current = _parent_hash(sibling_bytes, current)
        else:
            if sibling["side"] != "right":
                return False
            if index + 1 >= width and sibling_bytes != current:
                return False
            current = _parent_hash(current, sibling_bytes)
        index //= 2
        width = (width + 1) // 2
    return current.hex() == expected_root


def verify_manifest(manifest):
    """Rebuild all committed leaves and paths; reject any changed field or proof."""
    try:
        if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
            return False, "unsupported manifest schema"
        metadata = manifest.get("metadata")
        if not isinstance(metadata, dict):
            return False, "metadata must be an object"
        source_metadata = {
            key: metadata[key]
            for key in ("batch_id", "source_id", "sequence_start", "sequence_end", "created_at", "source_watermark")
            if key in metadata
        }
        expected = build_manifest({"metadata": source_metadata, "records": manifest.get("records")})
        if manifest != expected:
            return False, "manifest, root or inclusion proofs do not match the canonical rebuild"
    except (KeyError, TypeError, ValueError, RecursionError) as exc:
        # Untrusted nested manifest values and comparisons must fail closed.
        return False, "invalid manifest: " + str(exc)
    leaves = [expected["metadata"]] + [{"type": "record", **item} for item in expected["records"]]
    for index, leaf in enumerate(leaves):
        proof = expected["proofs"][index]
        path = {key: proof[key] for key in ("leaf_index", "leaf_count", "siblings")}
        if not verify_inclusion(leaf, path, expected["root_sha256"]):
            return False, "inclusion proof failed"
    return True, "Merkle batch verified offline; root commits to metadata and ordered record digests only."


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("selection")
    build.add_argument("--output", required=True)
    verify = sub.add_parser("verify")
    verify.add_argument("manifest")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            selection = strict_json_loads(Path(args.selection).read_text(encoding="utf-8"))
            result = build_manifest(selection)
            Path(args.output).write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print("Merkle batch compiled offline: root_sha256=" + result["root_sha256"] + " records=" + str(len(result["records"])))
            return 0
        manifest = strict_json_loads(Path(args.manifest).read_text(encoding="utf-8"))
        valid, message = verify_manifest(manifest)
        print(message)
        if valid:
            print("root_sha256=" + manifest["root_sha256"])
        return 0 if valid else 1
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError, RecursionError):
        print("Merkle batch operation rejected: invalid input or manifest.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
