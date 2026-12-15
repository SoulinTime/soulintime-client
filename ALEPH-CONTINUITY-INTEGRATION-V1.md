# Aleph continuity integration profile v1

**Status:** public integration design proposal. This document does not claim that an Aleph integration is deployed or that SoulInTime stores Aleph source content.
**Date:** 2026-12-15

## Purpose

SoulInTime provides an independent time-evidence and continuity primitive that another system can use without surrendering its source files or depending on SoulInTime to remain online. Aleph is a separate opportunity, authority and work-coordination system. This profile describes a narrow interoperability boundary.

## Responsibility split

- **Aleph / participant system:** owns its source records, identity and authority model, access controls, business logic, capability/need graph, relationships, work packets, delivery and acceptance records.
- **SoulInTime:** receives a SHA-256 commitment, returns a receipt, and after confirmation can provide a signed statement and OpenTimestamps proof. Verification is independently possible.
- **Bitcoin/OpenTimestamps:** provides the attested time bound for the committed bytes.
- **Human or authorized agent:** decides which record should be committed and what may be disclosed.

A timestamp does not prove the truth of a record, who authored it, whether an actor had authority, whether an event occurred at its asserted time, whether work was delivered, or whether a beneficiary accepted it.

## Safe integration sequence

1. Canonicalize a selected record locally using a pinned schema/version.
2. Hash locally. Do not upload the source record or private content.
3. Decide whether to stamp the individual record or a deterministic Merkle batch root.
4. Submit only the hash through the documented API or explicit MCP `stamp` tool.
5. Preserve receipt ID, exact hash, status and returned proof reference.
6. Treat pending, rate-limited, duplicate and refused states distinctly. Respect Retry-After and reset headers. Never blindly retry a create request.
7. Re-check using the read-only verification endpoint.
8. Accept a confirmed statement only after verifying its Ed25519 signature against the published key and independently checking the .ots proof against the hash and Bitcoin block.
9. Preserve proof bytes, statement, verifier version/result and inclusion path with the participant's own record.
10. Export a portable bundle so it remains verifiable without the hosted service.

## Current public contract to verify before integration

The repository's Agent Card and statement specification currently describe:
- SHA-256-only submission, with the original file staying with the caller.
- Public API and MCP paths for receipt creation and read-only verification.
- A signed `sit-statement/0.1` format using Ed25519 and JSON Canonicalization Scheme.
- OpenTimestamps proof verification and offline verifier implementations.
- One fresh hash per network per hour on the free path, with rate limiting and paid stamp balances above the allowance.
- No assumed bulk endpoint. For multiple items, a caller may create a deterministic Merkle tree locally and retain item inclusion proofs, subject to the current client contract.

These details are versioned and may change. Re-read the live Agent Card, OpenAPI description and API responses before production integration. Never copy an example height as a current result for a new hash.

## Aleph batch manifest guidance

A future integration may define a canonical, versioned manifest that lists:
- manifest schema/version and canonicalization profile;
- batch ID and ordered leaf hashes;
- domain-separated leaf type and stable source record ID;
- source record version and digest;
- sequence/checkpoint range and source watermark;
- duplicate and missing-range policy;
- Merkle algorithm, tree ordering and odd-leaf rule;
- root hash and inclusion path for each selected record;
- SoulInTime receipt ID, pending/confirmed state, signed statement and proof digest;
- verifier implementation/version and verification time.

The manifest itself is committed by root. A root proves the manifest bytes existed by the attested block; it does not prove that all source events were included. Sequence checkpoints, watermarks and independent reconciliation are required before making completeness claims.

## Privacy and retention

Never send private source documents, customer data, patient data, exact GPS, credentials, access lists or confidential commercial terms to a public chain. Hashes can still reveal equality or enable guessing attacks for low-entropy data; consider keyed commitments or salted commitments where independent public verification requirements permit. Keep keys and salts with the authorized owner.

Timestamping is not hosted content storage. Any separate storage integration requires its own explicit API, retention, export, deletion, access, pricing and security contract.

## Agent behavior

- `verify` is read-only and creates nothing.
- `stamp` is a write effect and requires explicit user/authority intent.
- `first_at` is an earliest-confirmed lookup, not a substitute for verifying the exact receipt.
- Cite only a confirmed, signature-valid statement with a matching independently verified .ots proof.
- Pending, rate-limited, refused or missing receipts must never be described as anchored.
- Agents must preserve the exact claim limitation: these exact bytes existed by the attested block.

## Conformance tests

A compatible adapter should test:
- valid hash, malformed hash and duplicate hash;
- pending, confirmed, rate-limited, refused and missing states;
- retry behavior without duplicate creation;
- signature verification, unknown key and unknown statement version;
- .ots proof hash mismatch and block mismatch;
- Merkle ordering, odd leaf, duplicate leaf and inclusion proof;
- missing sequence ranges and stale source watermarks;
- export and offline verification with SoulInTime unavailable;
- proof that no source file or private metadata is sent in the stamp request.

## Website and product communication

When presenting this integration on soulintime.com, preserve the service's own clear promise: hash on the participant's device; only the hash leaves; anyone can verify the proof; pending is not confirmed; the timestamp says existence by a block, not truth.

Do not position SoulInTime as Aleph's marketplace, chat, CRM, escrow or content host. Show Aleph as one possible external system using SoulInTime's evidence rail, not as an owner of the participant's records or relationships.
