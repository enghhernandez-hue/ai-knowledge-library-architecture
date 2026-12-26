# Engineering decisions

[Back to the case study](../README.md)

## 1. Keep processing independent of the source archive

A connector inventories permitted source IDs and revisions. An authorized job reads a specific revision and may create a temporary working copy in a separate storage location. The cleanup worker has permissions only for that location. A failed OCR job can retry without writing to the archive.

Separate input identity from execution identity. A source revision identifies the original evidence. The extraction job also records the segment, extractor version, model, and configuration. Repeating a job should return its completed result. Reprocessing with a new model should produce a reviewable candidate without replacing a curator's decision.

**Trade-off.** Revision tracking adds metadata and reconciliation work. It also lets the library investigate a bad transcript without rerunning an entire collection.

## 2. Represent evidence before consolidating claims

A scanned page, oral history recording, and digital text can describe the same event. Each observation retains a locator appropriate to its medium. A photograph uses a region mapped to the original coordinates. Audio uses an interval on the original recording. A word processing document can use a section and paragraph when page numbers vary.

In the demo, a locator identifies one observation within a revision. A production schema would add an observation ID for multiple claims in one passage. Related accounts can share a topic ID while maintaining their individual citations, translations, and release conditions.

**Trade-off.** Preserving conflicting accounts increases review effort. A single synthesized date would remove the evidence needed to investigate the discrepancy.

## 3. Decide access before ranking

A private evidence store supports curator review. A separate publication projection contains only the released text and approved citation fields. A reader query searches that projection. A future retrieval-augmented generation service would take only authorized passages as context and abstain when it lacks citable evidence.

A production release transaction records both the decision and an event for indexing. Consumers apply events by revision and reject stale updates. Withdrawal immediately denies access at the serving boundary, then removes stale index entries and caches. Test the interval between withdrawal and index refresh.

**Trade-off.** A separate projection requires synchronization. It narrows what an error in the public search service can expose.

## 4. Evaluate the pipeline by source type

| Concern | Measurement | Example acceptance check |
|---|---|---|
| OCR | Character error rate including diacritics | Compare handwritten and printed samples separately |
| Speech | Word error rate and timestamp drift | Listen to the cited interval and verify it contains the claim |
| Retrieval | Recall of authorized evidence and citation accuracy | The exhibit guide appears for the public query |
| Access | Restricted records in results, suggestions, logs, or context | A restricted-only query reveals no interview evidence |
| Recovery | Extra records after replay | Retrying a completed segment leaves the record count unchanged |
| Operating cost | Compute and review time per accepted observation | Compare extraction strategies on the same labeled sample |

These are proposed evaluation criteria. The repository contains no production measurements. The local tests cover the publication model only.

## 5. Start with Firebase and Supabase

The proposed static site uses Firebase Hosting. Firebase Authentication supplies identity to Supabase through its [third-party integration](https://supabase.com/docs/guides/auth/third-party/firebase-auth). A trusted operator assigns the authenticated claim. Application grants remain independent of that claim. Resolve the verified issuer and subject to a stable profile, and enforce access through narrow operations, PostgreSQL row-level security, and private storage policies. No administrative credentials belong in a client.

The pilot targets zero incremental platform charges within free quotas. Track database and vector growth, upload capacity, egress, and inactivity pauses. Constrain each upload to a single reserved quarantine object. Keep inspection isolated. Only an explicitly authorized release can update the reader projection.

**Trade-off.** A second vendor introduces identity integration and operational limits. Starting with PostgreSQL and pgvector avoids converting a document database when the application moves to managed PostgreSQL.

## 6. Rehearse a Google Cloud migration

Review the move when storage pressure, latency, downtime tolerance, or privileged workflows justify the operating cost. Keep Firebase identity stable. Move verified API operations to Cloud Run, application schemas and vectors to Cloud SQL, and permitted files separately to private Google Cloud Storage. Isolate provider-specific policy helpers from portable migrations. Size connection pools and test permission context across reused sessions.

Rehearse a restore with synthetic data. Check row counts, file digests, source locators, access denials, and search eligibility. Freeze writes for a final consistent copy, test target reads, and allow a single writer. Disable obsolete direct access. Before target writes, rollback can restore the old path after reconciling withdrawals. After target writes, replay and verify new events and objects first. Keep service closed if authorization cannot be verified.

Use scoped IAM, Secret Manager, Cloud Logging, and Cloud Monitoring in the target design. Terraform and GitHub Actions are planned for repeatable changes. Measure actual costs and restore times during future drills. No cloud services or migration tools run in the offline demo.
