# Continuity, shared access, and the evidence network

**Status:** proposal only. This document describes a target architecture and staged product direction. It does not claim that the current API, website, or Base44 application already implements these capabilities.

## 1. Product thesis

SoulInTime should evolve from a timestamp receipt into the evidence and continuity layer that sits inside the systems people already use.

People should not have to migrate their family, legal, business, healthcare, logistics, or creative workflows into a new platform. They should be able to create and verify evidence from a phone, email, messaging app, document system, CRM, calendar, case-management tool, or AI agent, then connect the resulting record to a governed continuity thread.

This is not a new social network, general-purpose file host, or replacement CRM. It is a portable record of what was asserted, contributed, agreed, witnessed, changed, and verified, with clear provenance and authority.

Core division of responsibility:
- SoulInTime: hashes, timestamps, evidence receipts, provenance links, portable verification.
- APRVE: identity, consent, authority, scoped delegation, approvals, revocation, and bounded commitments.
- Aleph: discovery, matching, coordination, integrations, workflow orchestration, and outcome learning.
- Existing systems: remain the operational home for messages, files, calendars, cases, contacts, and transactions. Connect through user-authorized APIs, webhooks, imports, exports, and share links.

These are linked capabilities, not competing databases. Keep one canonical record per event and expose different views for people, teams, and agents.

## 2. Current-state audit from live public documentation

The current SoulInTime product already documents:
- Local hashing; the original file is not uploaded to SoulInTime.
- A Bitcoin-anchored timestamp receipt and downloadable OpenTimestamps proof.
- Public, unlisted, and private visibility values in the composed receipt model.
- Unlisted sharing as link access: anyone with the link can open it.
- Private receipts as owner/payer-only; a private receipt returns 403 to an unauthorized reader.
- Threads, composed receipts, prior-receipt references, context packs, and no-account verification.
- Public feed and first-at behavior that excludes private and unlisted receipts.
- A receipt page and independent verification that can survive the website.

The public Date this flow documents Unlisted and Public as its visible choices. The openAfter field is explicitly a note, not an access lock. A private receipt is not the same as a private shared workspace.

Not established by the current public contract: named invitees on a private record; per-person read/contribute/approve permissions; witness roles; access expiry; delegated agent scopes; multi-party identity verification; audit history of permission changes; or revocation semantics for previously downloaded evidence.

Do not represent these as existing features until implemented and tested.

## 3. The central object: a continuity thread

A thread is a governed sequence of immutable event records. It is not a mutable document in which participants overwrite one another.

Conceptual records:
- Thread: stable identity, purpose, owner/custodian, participants, policy, retention settings, linked external systems.
- Event: one asserted occurrence or change, with actor, event type, client-observed time, server-received time where available, evidence references, and prior-event links.
- Contribution: a participant's own statement, attachment fingerprint, response, or correction. It never silently edits another person's contribution.
- Permission grant: who may perform which actions, on which scope, until when, and under which authority.
- Witness attestation: what the witness personally observed, with source identity and limits.
- Decision or commitment: what parties agreed to do, by whom, by when, and how completion is accepted.
- Outcome: observed completion, rejection, dispute, or unresolved status, linked to evidence.
- External reference: source system, record identifier, URL or connector reference, scope, and last successful sync metadata.

Every material change is a new event. A correction points to the earlier event and explains the correction. The earlier record remains visible to authorized readers.

## 4. Access model: move beyond public, unlisted, and private

Keep the existing visibility values for simple receipt sharing. Add a separate collaboration layer for shared threads and record collections.

### Permission roles

Roles are convenience bundles over explicit capabilities:
- Owner/custodian: manages the thread and grants permissions, subject to applicable governance.
- Reader: views only the records and fields explicitly shared.
- Contributor: adds their own events, files, comments, and responses; cannot alter another person's record.
- Reviewer: reads and submits a review or objection.
- Witness: adds a signed statement about what they personally observed.
- Approver: accepts or rejects a defined action or commitment.
- Delegate/agent: performs only named actions within a limited mandate, budget, scope, and expiry.
- Auditor/counsel: read-only access to a selected evidence bundle and its provenance.

One person may hold multiple roles, but grants must be explicit and inspectable.

### Permission dimensions

Each grant specifies:
- Principal: verified person, organization, or registered agent identity.
- Scope: one receipt, one event, a thread, a selected bundle, or a defined time range.
- Actions: read metadata, read content reference, download, contribute, witness, review, approve, export, delegate, administer.
- Conditions: expiry, purpose, case/project, required approval, and device/session constraints where justified.
- Issuer and authority: who granted it and the APRVE mandate or owner action that permits the grant.
- Revocation: who can revoke, when it takes effect, and what cannot be recalled.

### Critical security and privacy rules

1. Private means private. Do not expose a private receipt through public feeds, search, previews, embeddings, agent discovery, or guessable identifiers.
2. Unlisted means bearer-link access, not named-recipient access. Label it honestly.
3. A share link must not silently grant contribution or approval rights.
4. Read, contribute, witness, approve, and administer are distinct permissions.
5. Default to least privilege and minimum necessary disclosure.
6. Sensitive media and location stay in user-controlled or explicitly selected storage. Do not put private content or raw GPS into public metadata or Bitcoin.
7. Revocation stops future access through the service; it cannot claw back files, screenshots, proofs, or copies already downloaded.
8. An access grant or revocation is itself an attributable event. It does not rewrite the underlying evidence timestamp.
9. Possession of a receipt URL is not proof of identity or authority.
10. No covert tracking, hidden capture, or automatic location collection. Presence and location features require explicit purpose, notice, and consent.

### Identity and signing

Start with verified account invitations and signed-in sessions. Add passkeys and organization identity where justified. Each contribution should bind to an authenticated principal and a specific action. Where the client cannot provide strong identity assurance, label it as an account assertion rather than verified legal identity.

A cryptographic signature proves control of a key for that action; it does not automatically prove the human's civil identity, capacity, or truthfulness. APRVE governs the authority claim separately.

## 5. Example: child handoff continuity record

A family or mediator creates a thread for agreed handoffs. It is designed for coordination and contemporaneous recordkeeping, not surveillance or an automated custody verdict.

Possible event sequence:
1. The agreed handoff plan is recorded as a commitment, with the parties and permitted readers.
2. Parent A records that the child was made available for handoff. Optional evidence is captured only with appropriate consent and lawful basis.
3. Parent B records acknowledgement of receipt, or adds a separate statement if they disagree.
4. A neutral witness can attest only to what they personally observed.
5. A missed, late, changed, or disputed handoff becomes a new event. It does not erase the original plan or either parent's account.
6. A mediator or lawyer receives read-only access to selected events and the verification package.
7. Each party can export the authorized timeline and independently check the receipts.

The timeline distinguishes agreed plan, participant assertion, acknowledgement, independent witness, verified file integrity, unresolved disagreement, and missing evidence. It must never turn a timestamp into a truth score or legal finding.

## 6. Other high-value continuity scenarios

- Family memory and milestones: pregnancy, birth, medical milestones, family stories, promises, letters, and shared memories. Invite chosen family members; each contributor owns their own words and media.
- Care transitions: medication or care-plan handoffs between authorized caregivers, with strict minimum disclosure and no public medical content.
- Professional services: client instructions, drafts, approvals, delivery, acceptance, and later amendments.
- Property and estate: property condition, keys, inspections, maintenance, offers, disclosures, documents, and handover.
- Logistics and supply chain: custody transfer, shipment condition, delivery, exceptions, and signed handoff events.
- Construction and field operations: milestone photographs, inspections, change orders, approvals, and completion evidence.
- Newsrooms and creators: draft lineage, source files, publication versions, permissions, and attribution.
- AI work: user-authorized mandates, agent actions, tool outputs, generated artifacts, human approvals, and delivery evidence. Store hashes and authorized references, not private conversation dumps.
- Institutional governance: decisions, policy versions, approvals, implementation, tests, and observed outcomes.

Do not build separate products for each vertical first. Reuse the same event, participant, permission, evidence, commitment, and outcome primitives, then add vertical-specific templates.

## 7. Connect to the systems people already use

The integration strategy is additive and low-friction:
- Email: forward or BCC a message to create a fingerprinted event; reply with a receipt reference; use signed action links for invitations and approvals.
- WhatsApp and messaging: user-initiated share links, approved bot workflows, or OS share-sheet capture. Never scrape private conversations or silently ingest group chats.
- Files and cloud storage: connect to Google Drive, Dropbox, Box, OneDrive, and local files through OAuth and user-selected items. Keep the source file where it already lives; store a content hash and authorized reference.
- Calendars: attach agreed event details and subsequent attendance or acknowledgement events. Calendar presence alone is not proof that a person attended.
- CRMs and case systems: create a timeline event from an existing deal, matter, case, or customer record; write back the receipt link and status, not a second copy of the entire record.
- Documents and e-signature: fingerprint exact versions and connect approval/signature records. A timestamp is not a substitute for a qualified electronic signature.
- AI assistants and agents: expose scoped MCP tools and a stable API; agents request only authorized records, create proposed events, and require APRVE approval for consequential actions.
- Webhooks and API: support outbound event notifications, inbound signed events, idempotency keys, audit logs, and retry-safe delivery.

Integration rule: read first, least privilege, explicit write scopes, and no bulk ingestion by default. Keep the user's existing system as the source of truth for its own domain.

## 8. Machine-to-machine distribution without spam

Grow through utility and interoperability, not unsolicited messages or artificial referral loops:
- Publish a stable agent/API contract and machine-readable capability card.
- Let an agent discover an evidence capability, request a narrow scope, and receive a portable result.
- Make receipt verification free and accountless where the existing protocol allows it.
- Let people invite the next participant only when a real event or collaboration requires it.
- Provide a reusable add-evidence link and share-sheet action.
- Allow organizations and platforms to embed receipt creation and verification in existing workflows.
- Attribute referrals only with consent and clear disclosure; never pay for spam, fake records, or meaningless activity.
- Use pull-based discovery and opt-in subscriptions. Push only relevant, authorized updates.
- Give every agent a principal, mandate, allowed tools, rate limits, budget, expiry, and revocation path.

The growth loop is: useful event, portable proof, invited participant, independently verified contribution, recurring workflow, organization or platform integration. Each loop must deliver value before asking for more data or money.

## 9. Customer ladder: who to serve first

This is a proposed market sequence, not evidence of validated demand.

### Layer 1: individuals and families
People dating a file, memory, promise, milestone, family event, or important handoff. They are the simplest adoption surface and can invite another participant naturally. Keep capture and verification exceptionally simple.

### Layer 2: trusted professionals around those events
Mediators, family-law firms, lawyers, estate professionals, accountants, care coordinators, property managers, and independent witnesses. They can introduce repeatable workflows. Start with read-only evidence bundles and client-controlled invitations.

### Layer 3: operating businesses
SMBs and teams in property, construction, logistics, healthcare administration, professional services, media, and field operations. Sell a measurable workflow outcome: fewer disputed handoffs, faster evidence retrieval, reduced rework, cleaner approvals, or shorter time to resolve an exception.

### Layer 4: software platforms and integrators
CRMs, document systems, case-management products, storage providers, workflow tools, e-signature platforms, and vertical SaaS vendors. Provide APIs, SDKs, webhooks, and embedded UI. This is where distribution can multiply without asking each user to adopt a separate destination.

### Layer 5: AI platforms, agent networks, and institutions
Personal assistants, enterprise agent runtimes, model providers, agent marketplaces, insurers, large institutions, and public-sector systems. They need portable evidence, scoped authority, provenance, and machine-readable verification. Pursue after the API contract, security model, and repeatable external outcomes are proven.

Commercial discipline: choose one narrow outside paid workflow, prove the before/after value, measure repeat use and cost to serve, then expand. Do not mistake signups, machine calls, or unverified claims for customer outcomes. Keep the estate/property workflow as a candidate if it remains the best available route to a paying test; compare it against family handoff and professional-service workflows rather than assuming one wins.

## 10. Frontend direction: make the next action obvious

The current receipt page is proof-centric. Preserve its direct verification and downloadable proof, but progressively add a continuity surface.

### Receipt page
Keep proof prominent: status, confirmed block only when confirmed, download proof, check file, copy citation, and exact claim language. Make visibility explicit:
- Public: discoverable.
- Unlisted: anyone with the link.
- Private: owner/payer only under the current model.
- Shared thread: named participants and explicit roles, only after the collaboration backend exists.

Do not display a shared-with-selected-people promise before the backend enforces it.

### New record flow
Offer two primary actions: Date a file and Capture now. Then optionally connect it to an existing thread or create a new one. Ask for description, location, or participants only when useful. Keep location off by default.

### Thread view
A clean chronological timeline with event type, contributor, evidence status, permission scope, and dispute or acknowledgement state. Each item expands to its receipt, file reference, proof, and source details. Show gaps honestly.

### Share and invite
One invitation flow explains exactly what the recipient can do. Separate view this receipt from join this thread. Show expiry and revoke controls. Never conflate a link with identity.

### Mobile
Prioritize camera capture, upload/share-sheet, quick note, QR/link invitation, and offline export. Camera and microphone indicators must be obvious, and the user can stop capture at any time.

### Accessibility and language
Design mobile-first and make the core experience language-neutral where possible. Localize permission and consent language, not just buttons. Hebrew, English, and Spanish are sensible candidates for early validation, not a commitment to translate every screen before a buyer exists.

## 11. Technical architecture and API evolution

Do not change the current timestamp protocol to implement collaboration. Keep the current hash, receipt, statement, and OTS contract intact.

Add a separate collaboration service or bounded module with:
- Thread and event identifiers.
- Authenticated principals and organization membership.
- Permission grants and revocations.
- Append-only contribution and audit events.
- Signed invitation and action tokens with expiry, scope, nonce, and replay protection.
- Encrypted content references or user-selected storage connectors.
- Event/webhook delivery with idempotency and delivery receipts.
- Exportable continuity bundles containing only authorized records.
- An offline verifier for media hash, manifest hash, signed statement, and OTS proof.

The timestamp receipt should bind a canonical evidence envelope or event commitment. The envelope may reference prior receipts, but the verifier must make clear which exact bytes each receipt covers. Do not put private participant lists, raw GPS, or sensitive case content into public or permanently exposed metadata.

Candidate API shape, illustrative and not an existing contract:
- POST /threads: create a thread under an authenticated principal.
- POST /threads/{id}/invitations: issue a scoped, expiring invitation.
- POST /threads/{id}/events: append a new event or contribution.
- GET /threads/{id}/timeline: return only authorized events.
- POST /events/{id}/acknowledgements: append a participant acknowledgement.
- POST /events/{id}/witnesses: append a witness attestation.
- POST /grants/{id}/revoke: revoke future service access.
- POST /exports: create an authorized portable evidence bundle.

These endpoints are a design sketch only. Align them to the actual Base44/backend architecture before implementation.

## 12. Build order and acceptance gates

### Stage 0: verify what is already live
- Inspect the deployed frontend and backend, including Base44 functions and data entities.
- Map current visibility, authentication, ownership, media storage, threads, composed receipts, and private 403 behavior.
- Identify what is enforced server-side versus merely displayed in the UI.
- Record existing API contracts before changing anything.

### Stage 1: make single-user continuity excellent
- Capture now and date existing file.
- Create and append to a thread.
- Add a note or event without overwriting earlier events.
- Export media, manifest, receipt, and proof together.
- Verify the whole package offline.

### Stage 2: named read-only sharing
- Invite a second person to a private thread.
- Authenticate the recipient.
- Grant read-only access to selected events.
- Revoke access and test future access denial.
- Verify that old downloaded copies remain independently verifiable and cannot be recalled.

### Stage 3: contributions and witnesses
- Let each participant append their own statement or evidence.
- Add acknowledgement, objection, and witness event types.
- Preserve actor attribution and event order.
- Test impersonation, replay, duplicate delivery, concurrent writes, and permission escalation.

### Stage 4: professional and organization workflows
- Add read-only counsel/auditor bundles.
- Add organization membership, scoped delegation, retention, export, and audit.
- Integrate one existing business system with read-first permissions.

### Stage 5: agent-native distribution
- Publish stable API/MCP/A2A contracts.
- Give agents explicit APRVE mandates and limited tool scopes.
- Support event subscriptions, pull-based discovery, and user-approved write actions.
- Measure verified outcomes, not agent activity volume.

No stage is complete until its acceptance tests pass and the production system actually enforces the promised behavior.

## 13. Threat and abuse cases to test

- A participant shares an unlisted link outside the intended group.
- A user claims to be the other parent, lawyer, witness, or organization.
- A participant edits or deletes a contribution after another party relies on it.
- A revoked user tries an old link, API token, cached preview, or agent context.
- A compromised agent reads or exports records outside its mandate.
- A participant adds fabricated GPS or a staged camera feed.
- A witness attests to something they did not observe.
- A webhook is replayed, delayed, duplicated, reordered, or forged.
- A thread owner attempts to hide a relevant contribution from another party who has an applicable right to see it.
- A legal request or retention policy conflicts with a participant's deletion request.
- A proof or original file is downloaded before revocation and redistributed later.

The system should expose the scope and limits of evidence, preserve auditability, minimize data collection, and avoid making legal conclusions.

## 14. Commercial validation

Before broad rollout, test one workflow with a real outside buyer. Measure:
- Time to create a record.
- Time to retrieve and verify evidence later.
- Number of disputes or clarification loops avoided.
- Time from handoff or approval to accepted completion.
- Repeat use per customer.
- Integration and support cost.
- Willingness to pay and actual collected revenue.

A family can be an adoption and learning environment, but sensitive family matters should not be used as a marketing case study without explicit consent. A professional buyer may be the first payer; the people involved remain the owners of their own contributions and permissions.

## 15. Governance and source alignment

This proposal must be checked against the approved Aleph Bible before implementation:
- Do not confuse a timestamp with truth or identity.
- Preserve privacy, sovereignty, and user-controlled disclosure.
- Reuse the existing hourly OpenTimestamps model; do not create a second timestamping chain or unnecessary wallet.
- Do not create a second institutional memory or competing canonical record.
- Keep GitHub as the version-controlled source for approved protocol and engineering decisions.
- No production, billing, policy, or external-communication change is authorized by this proposal.

Open decisions OD-13, OD-14, and OD-16 remain open unless separately decided by the founder. This document does not close them.

## 16. Immediate next step

The highest-value next action is a read-only audit of the deployed SoulInTime/Base44 frontend and backend, followed by a gap map against Stages 0 and 1. The browser capture reference PR is not the live frontend. The public client repository does not contain the deployed Base44 UI, so no honest frontend modification can be claimed from that repository alone.


## 17. European legal and trust-service interoperability

The European opportunity is real, but the distinction between an ordinary electronic timestamp and a qualified electronic timestamp is critical.

Under eIDAS Article 41, an electronic timestamp cannot be denied legal effect or admissibility solely because it is electronic or non-qualified. A **qualified** electronic timestamp receives a presumption across EU Member States as to the accuracy of the date/time and integrity of the data to which it is bound. Article 42 sets requirements including an accurate UTC-linked time source and an advanced electronic signature or seal from a qualified trust service provider. The European Commission explains that qualified timestamps are provided by qualified trust service providers listed in national Trusted Lists.

SoulInTime's Bitcoin/OpenTimestamps proof should not be marketed as an eIDAS-qualified electronic timestamp or as automatically carrying the qualified presumption. Its value is different: independent, portable verification that exact bytes existed by a Bitcoin block. Legal effect and evidential weight remain matters for the applicable rules and decision-maker.

A sensible EU pathway is interoperability, not pretending to be a QTSP:
- Preserve SoulInTime's independent Bitcoin proof as an additional evidence layer.
- Explore integration or partnership with an existing qualified trust service provider for workflows that require a qualified electronic timestamp.
- Bind the same exact document hash or canonical evidence envelope to both proofs, making the distinct claims and issuers explicit.
- For delivery/receipt workflows, separately assess qualified electronic registered delivery services; a timestamp alone does not prove an identified addressee received a message.
- Build a portable evidence bundle that contains the original file or authorized reference, SoulInTime proof, any QTSP statement, identity/signature evidence, delivery evidence, and validation instructions.
- Have EU counsel and the relevant QTSP assess the intended workflow and jurisdictions before making legal or compliance claims.

This is a potential partnership and enterprise distribution route, not a current SoulInTime certification or a claim of court acceptance in any particular case.

Primary sources:
- European Commission, eSignature FAQ: https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/880312429/eSignature+FAQ
- Regulation (EU) No 910/2014 (consolidated text), Articles 41 and 42: https://eur-lex.europa.eu/eli/reg/2014/910
- European Commission, trust services FAQ: https://digital-strategy.ec.europa.eu/en/faqs/questions-answers-trust-services-under-european-digital-identity-regulation
