# Aleph Economic Event Evidence Profile v0.1

**Status:** Public integration design proposal. This profile does not claim that SoulInTime has implemented a new API, stores economic records, moves funds, or verifies the underlying commercial event.
**Relationship:** Additive to `ALEPH-CONTINUITY-INTEGRATION-V1.md`, `SPEC-statement-v0.1.md` and the existing Aleph Merkle batching profile. It does not modify the pinned `sit-statement/0.1` format.
**Purpose:** Define how an independent economic system may preserve selected, privacy-conscious evidence checkpoints through SoulInTime without treating timestamping as proof of a transaction or outcome.

## 1. Responsibility boundary

- **Economic source system:** owns the full transaction, agreement, customer, accounting, delivery and dispute records.
- **Participants and their authority systems:** decide whether a record may be committed, disclosed or shared.
- **Aleph / Institution:** may coordinate references and verify compatible evidence under its own authority and outcome contracts.
- **SoulInTime:** receives a hash commitment and, after confirmation, provides its existing signed statement and OpenTimestamps proof.
- **Bitcoin / OpenTimestamps:** provides an attested time bound for the committed bytes.

SoulInTime does not become an escrow, payment processor, accounting ledger, identity provider, contract authority, delivery verifier or reputation service.

## 2. What an economic timestamp can and cannot say

A confirmed statement can support only this claim:

**These exact committed bytes existed by the attested Bitcoin block.**

It does not establish:
- that a purchase, payment, refund, delivery or other real-world event occurred;
- who authored or approved the record;
- that a signer had legal identity, capacity or authority;
- that the underlying statement is true or complete;
- that a beneficiary received value or accepted the result;
- that a payment cleared, was irreversible, or was not later refunded or reversed.

Those claims require source-issued evidence and their own verification. For example, a payment claim needs an authoritative provider statement or independently obtained processor evidence, not merely a timestamp of an internally written receipt.

## 3. Eligible checkpoints

Do not stamp every click, model call or low-value telemetry event. Select material checkpoints whose continuity matters:

- exact offer or commitment terms digest;
- accepted amendment or cancellation;
- authorization receipt digest, where lawful and appropriate;
- delivery artifact or milestone digest;
- independent verification report digest;
- beneficiary acceptance, partial acceptance or dispute record digest;
- payment-provider receipt, refund or reversal evidence digest;
- allocation decision or contribution agreement digest;
- material correction, revocation or incident-resolution record.

A participant may choose to anchor none of these. Each checkpoint requires its own purpose, disclosure and retention decision.

## 4. Event envelope and commitment

The source system retains a versioned event envelope with, where applicable:

- schema and canonicalization version;
- event ID, event type and source system;
- source record ID, version and digest;
- relationship, commitment and cycle references;
- principal, actor and beneficiary references kept private or selectively disclosed;
- occurred-at and recorded-at timestamps, with their semantics;
- issuer and signature reference, if any;
- authority reference, if relevant;
- prior-event, causation and correction references;
- visibility, purpose, retention and disclosure policy;
- evidence classification and known limitations.

Canonicalize locally using the pinned profile already adopted by the caller. Hash locally. Do not upload the event envelope, contract, invoice, customer details, payment metadata, private identities, credentials, keys or source artifacts.

For batched events, reuse the existing Aleph/SoulInTime Merkle batching profile and its versioned test vectors. Do not create a competing tree format or modify `sit-statement/0.1`. The private batch manifest should preserve ordered leaf IDs, schema/canonicalization version, source watermarks, missing/duplicate policy, root, inclusion paths, SoulInTime receipt, confirmation state and offline verifier result.

## 5. Privacy and selective disclosure

A plain hash does not make predictable information confidential. Amounts, invoice numbers, short status values or public identifiers may be guessed or correlated.

- Prefer a salted, domain-separated commitment where the existing approved batching profile supports it.
- Keep salts, source records and inclusion manifests with the authorized owner.
- Disclose the original bytes and inclusion path only to a verifier who is entitled to see them.
- Do not put personal data, sensitive commercial terms, customer records, children's data, exact locations, credentials or private keys in public repositories or public chain transactions.
- Consider whether anchoring the same digest repeatedly reveals equality or relationships.
- Apply purpose limitation, retention and correction policy before submitting a commitment.

## 6. Verification sequence

1. Verify the source record under its own schema and authority rules.
2. Verify any issuer signature or provider evidence independently.
3. Recompute the canonical bytes and digest.
4. Verify the event's Merkle inclusion path against the retained batch root.
5. Verify the SoulInTime signed statement and its key.
6. Verify the OpenTimestamps proof against the committed root and Bitcoin block.
7. Report each result separately, including unknowns and limitations.

A valid timestamp cannot upgrade an unverified source claim into a verified economic event. A confirmed batch root does not prove that the batch included every required event; sequence coverage and source reconciliation remain necessary.

## 7. Corrections, disputes and reversals

Anchored bytes are immutable evidence of what was committed, not immutable truth. Never edit or erase the original event to hide a correction.

Create a new source event that references the event it corrects, supersedes, disputes, refunds or reverses. Preserve both histories. The verifier must show the current state and the underlying chronology without implying that a later correction changes what the earlier bytes said.

## 8. Conformance cases

An adapter should test:
- pending, confirmed, refused, rate-limited and missing statements;
- unknown statement versions and retired keys;
- signature, digest, block and proof mismatches;
- duplicate and reordered Merkle leaves;
- missing sequence ranges and stale source watermarks;
- unauthorized disclosure and attempts to submit private payloads;
- predictable low-entropy values and repeated-digest correlation;
- correction, dispute, refund and reversal events;
- offline verification with the hosted SoulInTime service unavailable.

## 9. Product communication

A clear user-facing explanation should say:

- The source record stays with its owner.
- The client hashes selected bytes locally.
- Only the commitment is submitted.
- Pending is not confirmed.
- Anyone can independently verify a confirmed proof.
- The proof establishes existence by a block, not truth, identity, authorization, delivery, acceptance or payment.

This profile is an integration contract proposal only. Any production adapter, new website language, new endpoint or change to the SoulInTime service requires separate review and authorization.
