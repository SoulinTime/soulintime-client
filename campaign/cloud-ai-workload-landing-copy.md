# Proposed addition to /for-agents: Cloud and AI workload evidence

**Status:** copy proposal only. Not published. Reconcile with the live page and issue #9 before any website edit.

## Hero

### Give every model release a time-proof that survives your platform.

Fingerprint a model package, evaluation report, release manifest or change record inside your own pipeline. SoulInTime receives only the SHA-256 digest. Once confirmed, a signed statement and OpenTimestamps proof let anyone independently check that those exact bytes existed by a Bitcoin block.

Keep your model registry, artifact store, approvals and deployment records. SoulInTime adds a portable time-evidence layer.

Primary action: **Verify an existing receipt without creating anything.**

Secondary action: **Read the integration guide.**

## Use cases

### Model and dataset releases
Create a manifest of the exact model files, configuration and tokenizer versions. Hash the manifest locally. The resulting statement dates those exact manifest bytes; it does not validate model quality, dataset rights or safety.

### Evaluation and benchmark reports
Fingerprint the exact report and the evaluation configuration that produced it. Keep the report and source artifacts in your own storage. A timestamp does not establish that the evaluation was fair, reproducible or representative.

### Software and infrastructure releases
Fingerprint a release archive, SBOM, infrastructure plan or signed change record. A timestamp does not prove that a deployment occurred or that the deployed environment still matches the artifact.

### Incident and audit evidence
Fingerprint an approved evidence manifest or finalized report. Review privacy and disclosure risk before submission; a hash can still identify a known artifact, and submission timing can reveal information.

## How it fits

1. Your pipeline creates the final artifact or evidence manifest.
2. Your runner computes SHA-256 locally.
3. An explicitly enabled step sends only the digest.
4. SoulInTime returns a receipt. Pending is not a Bitcoin statement.
5. After confirmation, retain the signed statement and .ots proof alongside your own artifact.
6. Anyone can verify independently, including offline.

For more than one fresh receipt per network per hour, build a deterministic Merkle tree on your side and submit one root. Preserve every leaf's inclusion path. There is no batch endpoint.

## Proof boundary

A confirmed statement establishes only that the exact bytes matching the digest existed by the stated Bitcoin block. It does not establish authorship, identity, approval, truth, safety, compliance, deployment success or legal conclusions.

For a stronger provenance chain, link the timestamp to independently verifiable source-control, build, signer, approval and deployment records. Those systems retain their own authority and source of truth.

## Technical path

- API and MCP for integration.
- Read-only verification is free.
- Receipt creation has a documented free allowance and published pricing; confirm API-specific billing before promising a volume plan.
- Offline verifier and OpenTimestamps proof for independent checking.

## First pilot

Start with one provider, one existing pipeline and one non-sensitive artifact class. Prove the full path in the buyer's actual runner before describing that provider integration as tested.
