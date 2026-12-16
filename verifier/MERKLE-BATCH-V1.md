# SoulInTime Merkle batch manifest v1

**Status:** experimental offline reference implementation in review. Not a bulk API, hosted storage feature, or deployed Aleph integration.

## Purpose

When many records need a common time anchor, a participant can build one deterministic Merkle batch locally, send only its root hash to SoulInTime, and retain the manifest and each record's inclusion proof. The original records never leave the participant's system.

## Commitment rules

- Schema: `sit-merkle-batch/1`.
- Canonicalization: the v1 ASCII/integer/string subset of RFC 8785 JCS, UTF-8, sorted keys, no whitespace. Identifiers are bounded ASCII opaque IDs; no names, emails, raw GPS, credentials or source content.
- Metadata is a dedicated first leaf. It commits to the batch ID, source ID, sequence interval, creation time, source watermark, record count and computed missing ranges.
- Record leaves contain only opaque record ID, version, positive sequence number and the SHA-256 digest of the participant-held source record.
- Records are ordered by sequence, then record ID and version. Duplicate sequence numbers and duplicate record-ID/version pairs are rejected.
- Leaf hash: `SHA256(0x00 || JCS(leaf))`.
- Parent hash: `SHA256(0x01 || left_hash || right_hash)`.
- Odd-leaf rule: duplicate the final hash at that level. The verifier checks the duplicate explicitly.
- The root commits to both metadata and all ordered record digests. Every leaf receives an inclusion proof.

## What a proof establishes

A valid inclusion proof establishes that a particular leaf is included in the batch represented by the root. If that root is later confirmed by a valid SoulInTime statement and OpenTimestamps proof, the batch commitment existed by the attested Bitcoin block.

It does not prove that the source system supplied every event, that sequence numbers were truthful, that the record contents are true, who authored them, or that an actor had authority. Missing sequence ranges are disclosed, not silently filled. A source watermark is an assertion by the source owner, not an independently verified completeness guarantee.

## Use

Create a selection JSON with exactly two top-level fields: `metadata` and `records`. Each record includes `record_id`, `record_version`, `sequence` and `sha256`. The hash is computed locally over the participant's canonical source record bytes.

```sh
python3 verifier/merkle_batch.py build selection.json --output batch-manifest.json
python3 verifier/merkle_batch.py verify batch-manifest.json
```

Only after local review should the participant submit the resulting `root_sha256` through the existing explicit SoulInTime stamp API or MCP `stamp` tool. Stamp is a write effect; verify is read-only. A pending receipt is not a confirmed time statement. Preserve the exact manifest, inclusion proofs, receipt, signed statement, .ots proof and offline verifier result.

No batch endpoint is implied. This implementation is offline only and creates no SoulInTime receipt.
