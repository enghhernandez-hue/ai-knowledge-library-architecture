# AI Knowledge Library Architecture

**A systems design case study in multimodal ingestion, evidence provenance, and access-controlled retrieval.**

A scanned exhibit guide says an observatory opened in 1982. A recorded interview says 1981. The library can publish the guide, but the speaker only authorized internal research. How should a search engine answer “When did the observatory open?”

A curator needs both accounts to investigate the discrepancy. A public reader should see only the guide's claim and page citation. Even a search for “1981” must keep the restricted interview out of the reader's results.

[Run the example](#run-the-example) · [Design decisions](docs/decisions.md) · [Acceptance tests](test_demo.py)

## System design

~~~mermaid
flowchart TB
    subgraph Input["Read-only source archive"]
        A["Scans and photographs"]
        B["Audio interviews"]
        C["Digital documents"]
    end
    A --> D["OCR and region mapping"]
    B --> E["Timestamped transcription"]
    C --> F["Text and table extraction"]
    D --> G["Versioned evidence records"]
    E --> G
    F --> G
    G --> H["Private curator search"]
    G --> I{"Editorial approval"}
    I -->|Approved| J{"Release rights"}
    I -->|Revise| K["Review queue"]
    J -->|Restricted| L["Internal use only"]
    J -->|Cleared| M["Explicit publication"]
    M --> N["Public search index"]
    N --> O["Reader search and citations"]
~~~

**Design scope.** The diagram describes a proposed cloud architecture. The runnable Python model starts with synthetic extraction results and demonstrates the review and publication rules. It runs in memory with no services, credentials, network calls, or AI inference.

| Layer | Design choice | What can go wrong |
|---|---|---|
| Ingestion | Read-only connectors and isolated processing copies | Cleanup accidentally changes the archive |
| Extraction | Route by media type and preserve page, region, or timestamp | A transcription loses the location needed to check a claim |
| Knowledge model | Keep each observation tied to its source revision | Similar statements collapse into one misleading answer |
| Review | Separate editorial acceptance from permission to publish | A verified private interview appears in public search |
| Retrieval | Build a public projection from explicitly released records | Ranking or generated summaries expose restricted evidence |

## Run the example

Use Python 3.9 or later from the repository root. The standard library is sufficient.

~~~sh
python3 demo.py
python3 -m unittest -v
~~~

Expected output from the demo:

~~~text
curator
  The observatory opened in 1982. [Exhibit guide v1, page 4]
  The observatory opened in 1981. [Oral history v1, 00:42-00:55]
reader
  The observatory opened in 1982. [Exhibit guide v1, page 4]
~~~

The dates and sources are fictional. Approval means a curator accepted the observation as a faithful account of its source. It does not settle the historical dispute.

## What the tests establish

The seven tests cover conflicting observations, audience-specific results, release restrictions, role and approval checks, replay protection, revision isolation, and withdrawal. Try changing the interview's release permission in the example. The interview still requires an explicit publication decision.

The demo accepts a role argument from a trusted test harness. A deployed system would derive the role from a verified session, enforce permissions in storage and the API, and keep private records out of the public retrieval service. The [decision record](docs/decisions.md) covers these boundaries, failure handling, and evaluation before deployment.

## Deployment design and migration path

The proposed pilot pairs Firebase Hosting and Authentication with Supabase PostgreSQL, pgvector, and private Storage. A release projection keeps the reader search path separate from internal evidence. The design preserves the identity issuer and relational model if operational needs later justify dedicated Google Cloud services.

~~~mermaid
flowchart LR
  UI[Static Firebase Hosting] --> Auth[Firebase Authentication]
  UI -->|ID token| API[Scoped Supabase operations]
  API --> DB[PostgreSQL and pgvector]
  API --> Objects[Private Supabase Storage]
  API -.->|API transition| Run[Cloud Run]
  DB -.->|Validated restore| SQL[Cloud SQL]
  Objects -.->|Separate object copy| GCS[Google Cloud Storage]
~~~

Dotted lines show planned transitions. The [deployment decision](docs/decisions.md#5-start-with-firebase-and-supabase) explains identity mapping, policy portability, cost limits, and rollback. The Python example runs offline and makes no claims about deployed infrastructure.
