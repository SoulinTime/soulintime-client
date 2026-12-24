# SoulInTime Evolution Record: who, what, why, authority and outcome

**Status:** proposal for review. Not a deployed feature, API contract, new statement version, or production authorization.
**Date:** 2026-12-24

## 1. The product

SoulInTime can preserve the history of meaningful change. Each addition, correction, decision, release, handoff, verification, acceptance, dispute, rollback or retirement can have a portable Evolution Record answering:

- What changed, and which exact before/after artifacts are involved?
- Who proposed, authored, reviewed, approved, executed, published and independently verified it?
- Who was intended to benefit, and who accepted or disputed the result?
- Why was the change made? What need, evidence, risk or opportunity motivated it?
- What was expected, what actually happened, what resources were used, and what remains unknown?

This is more than a changelog. It is an evidence-linked account of how a project, system, agreement or body of work evolves. The owner keeps the record and can verify it independently.

## 2. Preserve the trust boundary

Do not change the pinned sit-statement/0.1 format.

A confirmed SoulInTime statement proves only that the exact committed bytes existed by the attested Bitcoin block. It does not prove authorship, identity, authority, truth, consent, delivery or acceptance.

The Evolution Record is a separate, versioned artifact. Participants may sign it, and its digest may be timestamped using the existing SoulInTime receipt flow.

| Evidence layer | Can establish | Cannot establish alone |
|---|---|---|
| Content digest | Exact bytes match a digest | Who created them or whether they are true |
| Participant signature | A holder of a private key signed the record | Real-world identity, role or authority |
| Identity/key binding | A key is associated with a stated person or organization under a stated method | Authority for this specific action |
| Authority evidence | A referenced grant, policy, contract or decision authorizes a defined action within scope and time | That the action was performed correctly |
| SoulInTime statement and OpenTimestamps proof | The committed bytes existed by the attested Bitcoin block | Truth, authorship, authority or event time |
| Independent verification | A verifier checked specified properties using identified evidence and version | Correctness beyond the checks performed |
| Beneficiary acceptance | A recipient accepted a defined deliverable under a stated method | That every downstream effect was beneficial |

A signature proves use of a key, not automatically a human identity. A role label is a claim until supported by an identity or authority source. Never collapse these into one green checkmark.

## 3. Role-separated attribution

A record may contain multiple participants. One participant may hold multiple roles, but the roles remain separate:

- proposer: raised the need, idea or change;
- author: prepared the change or record;
- reviewer: examined it and recorded findings or dissent;
- approver: issued a decision under referenced authority;
- executor: performed the action;
- publisher: made the resulting artifact available;
- verifier: independently checked specified properties;
- beneficiary: person or organization intended to benefit;
- acceptor: recipient who accepted, rejected or disputed a deliverable;
- witness: attested to a directly observed event, with method and limits stated.

Each role entry should include a stable participant reference, role, action scope, key identifier or signature reference where applicable, and supporting evidence. Do not infer approval from authorship, execution, repository ownership or a timestamp.

## 4. Record why, not only what

Capture decision context in structured, concise form:

- need or opportunity being addressed;
- source references and evidence digests;
- baseline state and observation time;
- expected outcome and measurement method;
- alternatives considered, including doing nothing;
- reason for selecting this change;
- known constraints, dependencies and risks;
- reversibility and rollback or correction path;
- parties bearing cost, risk or operational burden;
- affected parties and consent/disclosure basis;
- confidence and explicit unknowns.

A rationale is an explanation, not proof. Preserve dissent and rejected alternatives rather than rewriting history to make the final decision look inevitable.

## 5. Lifecycle and corrections

Use linked records rather than editing history in place:

proposed → reviewed → authorized → executed → verified → accepted | rejected | disputed

Not every change requires every stage. A stage may be not_applicable, not_yet_known or not_authorized. Absence must not imply success.

A later record may correct a factual error, supersede a prior record, revoke or narrow authority, record a rollback, dispute a claim, withdraw consent for future processing/disclosure, or append an outcome. It references the earlier record digest and explains the relationship. Never mutate an already timestamped record and present it as the original.

Keep distinct times:
- event_time: when the described action is claimed to have happened;
- observed_time: when an observer or source observed it;
- recorded_time: when this record was created;
- anchored_time_bound: derived only from verified Bitcoin/OpenTimestamps evidence.

Never present block time as event time.

## 6. Minimal portable record envelope

The first version should be canonical JSON with a pinned schema and deterministic serialization. Proposed top-level fields:

- schema: versioned identifier, such as sit-evolution/0.1;
- record_id: stable random identifier, not a secret;
- subject: stable reference to the project, artifact, agreement or capability;
- change: type, summary, before digest, after digest and affected component references;
- why: need, evidence references, alternatives, rationale and expected outcome;
- participants: role-separated claims and signatures;
- authority: decision/grant reference, scope, issuer, validity interval and revocation-check reference;
- timeline: event, observation and record times with source references;
- verification: checks performed, verifier identity/key, version, result and limitations;
- acceptance: beneficiary response, criteria, date/method, or pending/rejected/disputed state;
- resources: optional declared time, money, compute or other material resources, with source and confidence;
- privacy: visibility, disclosure purpose, retention, redaction and consent basis;
- relations: prior, parent, supersedes, corrects, rollback and related record digests;
- signatures: signatures over canonical bytes, with algorithm and key identifiers.

This is a design outline, not a finalized schema. Field names, canonicalization, signature domain separation, key lifecycle and conformance vectors require review before implementation.

## 7. SoulInTime.com experience

The proposed website workflow should be useful without requiring an account or uploading private source files.

### Create
1. Choose a change type.
2. Enter what changed and why it matters.
3. Add role-separated participants, including pseudonyms and organization references.
4. Attach evidence by digest or user-held references, not default file upload.
5. Add the authority reference and scope, or explicitly mark authority unverified/not applicable.
6. Record expected outcome and acceptance criteria.
7. Preview the exact canonical record.
8. Sign locally with participant keys where available.
9. Hash locally and request a receipt only after explicit user confirmation.
10. Download the record, signatures, receipt, confirmed statement when available, OpenTimestamps proof and verification instructions as a portable bundle.

### Verify
- check canonical bytes and digest;
- verify participant signatures and key identifiers;
- display identity and role claims with their actual trust level;
- show authority evidence, scope and validity separately from signatures;
- verify the SoulInTime statement signature and OpenTimestamps proof;
- distinguish pending, confirmed, refused, missing, revoked, unknown and disputed;
- show exactly what was checked, by which verifier version, and what was not checked;
- support offline verification and export.

### View history
A user may locally assemble a timeline from their own records. Public pages and share links must be opt-in and disclose only selected fields. A timestamp receipt is not permission to publish the underlying record.

## 8. Privacy and data minimization

- Canonicalize and hash on the participant's device.
- Send only the digest to the existing SoulInTime stamp endpoint.
- Never put personal data, customer details, confidential rationale, credentials, exact locations, private authority documents or unredacted commercial terms into a public hash manifest.
- A plain hash can reveal equality and enable guessing attacks against predictable content. Consider a random nonce or keyed commitment when appropriate; keep opening material with the owner.
- Hashing does not anonymize data.
- Public, unlisted and private visibility must be explicit, never inferred from a receipt.
- Consent withdrawal can stop future processing or disclosure where supported, but cannot make already published or Bitcoin-anchored bytes disappear. Explain this before stamping.
- Do not introduce hosted content storage, identity custody, escrow or a permanent central participant database.

## 9. Batch and continuous history

For many changes, callers can canonicalize records locally, create a deterministic Merkle tree and stamp one root using the existing receipt system, retaining each leaf and inclusion path.

A batch manifest should include schema and canonicalization versions, ordered leaf digests, domain-separated record types, source sequence/checkpoint range and watermark, duplicate/omission/ordering rules, Merkle algorithm and odd-leaf rule, root and inclusion paths, SoulInTime receipt/proof references, and verifier version/result.

A Merkle root commits to manifest bytes. It does not prove the source supplied every event or that the batch is complete. Completeness requires source watermarks and independent reconciliation.

## 10. Threats and failure cases

Test for false role claims; self-approval without authority; stolen, rotated or revoked keys; expired or out-of-scope grants; signatures over different canonical bytes; backdated event times; omitted or reordered batch events; false or selectively reported outcomes; colluding reviewers; later disputes or consent withdrawal; pending/refused/missing receipts; loss of the website or original application; and metadata that exposes personal information.

The verifier should fail closed on unknown schema versions, invalid signatures, missing required authority evidence, malformed inclusion paths and unverified proof states. It may display an unverified claim, but must never present it as verified.

## 11. What not to build

Do not create a new blockchain, token, wallet, identity authority, marketplace, CRM, social network, project-management system, content host or permanent server-side event database.

Do not modify pinned sit-statement/0.1. Do not claim SoulInTime proves truth, identity, authority or beneficiary outcomes. Do not stamp every minor edit separately. Batch suitable records locally and stamp meaningful checkpoints.

## 12. Delivery sequence

1. Contract review: terminology, threat model, privacy warnings and schema boundaries.
2. Portable local prototype: canonical JSON, signatures, verifier, fixtures and downloadable bundle. No live stamp calls in automated tests.
3. Conformance tests: valid, tampered, wrong-key, revoked-key, expired-grant, backdated-event, missing-evidence, dispute and offline cases.
4. Website preview: create/preview/sign/hash/download, with no automatic submission or default public disclosure.
5. Explicit stamp integration: reuse the existing receipt API and show pending until independently confirmed.
6. Timeline and sharing: only after local verification and privacy review; opt-in disclosure.
7. Independent pilot: one individual, one team and one software-change workflow.

## 13. Success criteria

An independent person using only the exported bundle can answer:
- what exact change is described;
- who made each role claim and which key signed it;
- what supports identity and authority, and what remains unverified;
- why the change was proposed and which alternatives were considered;
- what action was actually taken;
- what independent checks were performed;
- whether the beneficiary accepted the result;
- what changed later, including disputes, revocations and corrections;
- whether the record and timestamp proof still verify offline.

A beautiful timeline without this precision is not sufficient.

## 14. Implementation boundary

The public repository documents the client, protocol and integration profile. It does not establish that production SoulInTime.com page source or Base44-hosted functions are available here for direct editing. This proposal requests review and a website implementation plan; it does not claim a live website change.

No production deployment, paid stamp, account change, identity enrollment or public disclosure is authorized by this proposal.
