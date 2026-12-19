# Cloud and AI workload evidence

A provider-neutral starting point for adding SoulInTime evidence to an existing build, model-release or deployment pipeline.

The helper hashes a file inside the runner. In submit mode, it sends only the SHA-256 digest to SoulInTime. It never uploads the artifact, reads cloud credentials, calls a cloud-provider API, polls, or retries.

## What this is useful for

Choose a final, immutable artifact or manifest that already exists in your pipeline:

- model package or model-card bundle;
- evaluation report or benchmark result;
- container image digest or release manifest;
- software bill of materials (SBOM);
- infrastructure-as-code plan;
- signed deployment or change record;
- incident report or evidence manifest.

Prefer a manifest that binds related artifacts by their own hashes. Keep the manifest and source artifacts in your own storage.

## Run locally or in a CI runner

Requirements: Bash, sha256sum, awk, and (only for submit mode) curl.

First calculate the digest without making a network request:

    bash examples/cloud-ai-workload/soulintime-evidence.sh path/to/release-manifest.json

Only when a receipt is intentionally requested:

    bash examples/cloud-ai-workload/soulintime-evidence.sh --submit path/to/release-manifest.json

The second command creates an external receipt request. Review the response and preserve its request/receipt reference. It does not mean the Bitcoin timestamp is confirmed.

## Add it to a hyperscaler pipeline

Run the same shell command as a step after the final artifact or manifest has been produced and before the pipeline discards its workspace. The script has no AWS, Azure or Google Cloud SDK dependency and does not require cloud credentials.

The shell contract is intended to be portable to runners used by AWS CodeBuild, Azure Pipelines and Google Cloud Build. This repository example has not yet been exercised in each provider's hosted runner, so provider-specific compatibility must be tested before claiming a certified integration.

Recommended rollout:
1. Start with the dry-run command in a non-production pipeline.
2. Confirm the exact file being hashed is the final artifact or manifest.
3. Review whether the digest itself, its timing and its association with a release are safe to disclose.
4. Enable --submit only as an explicit, owner-approved pipeline action.
5. Preserve the artifact, digest, receipt response, signed statement and OpenTimestamps proof in the customer's own evidence store.
6. Verify the statement independently before citing it.

## What a confirmed statement means

A valid SoulInTime statement says that the exact bytes matching the SHA-256 digest existed by the stated Bitcoin block. It does not establish:

- who created, approved or deployed the artifact;
- that a model, dataset, report or configuration is correct or safe;
- that a cloud deployment actually occurred or remained in that state;
- that an evaluation was fair or representative;
- legal authorship, ownership, compliance or non-repudiation by itself.

For stronger release provenance, bind the digest to independently verifiable source-control, build, approval, signer and deployment evidence. SoulInTime supplies the time/evidence component; it does not replace those systems or their authority.

## Privacy and operational boundaries

- The file is hashed locally. The file contents are not sent.
- Hash-only does not mean metadata-free. A known or guessable artifact can be identified by its digest, and the fact/timing of a submission may itself be sensitive.
- Do not submit secrets, credentials, private prompts, customer data or restricted artifacts without an explicit data-handling review.
- A pending receipt is not a confirmed statement. A refusal or rate limit is not a statement.
- The helper does not retry, poll or create additional receipts automatically.
- Verification is read-only. Receipt creation is an external write.

## Commercial integration hypothesis

A practical paid engagement could help a platform or AI team select the right evidence artifacts, add the pipeline step, preserve offline-verifiable proof bundles, and document the limits of each claim.

This is a proposed service package, not a claim that provider-specific integrations, enterprise support, compliance certification or customer demand have already been established. Validate one workload, one artifact class and one provider with a design partner before expanding.

See the commercial pilot brief at ../../campaign/cloud-ai-workload-evidence-pilot.md for the proposed buyer, scope and validation criteria.

## Local helper test

Run the network-free contract test:

    bash examples/cloud-ai-workload/test_soulintime_evidence.sh

The test replaces curl with a fixture. It verifies that dry-run makes no request, submit sends the digest rather than file contents, paths with spaces work, and the response is surfaced without claiming confirmation. It never contacts SoulInTime or creates a receipt.
