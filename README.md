# NEXO — Synthetic Evidence Reconciliation Demo

This is an independent, **sanitized technical demonstration** associated with the NEXO Corporate product concept. It is not a copy of the private NEXO product, not a court integration, and not a service for real cases. Every case identifier and document hash in this repository is invented for testing.

## What it demonstrates

- A simple Python domain model of docket events and linked document metadata.
- Deterministic date matching and detection of missing or unmatched documents.
- Duplicate content detection using supplied SHA-256 digests (not file hashing).
- Explicit human-review flags rather than unsupported automatic legal conclusions.
- Input validation, stable output ordering and seven unit tests.

## Run

Requires Python 3.10+; no third-party packages.

    python -m nexo_demo examples/demo.json
    python -m unittest discover -s tests -v

## What this does not do

No requests to courts, DataJud, DJE, APIs, commercial services or external URLs. No authentication, multi-tenant security, OCR, PDF parsing, document authenticity checks, legal advice or deadline calculation. Matching metadata does not establish that a document is correct or legally valid.

## Relationship to NEXO Corporate

The private product contains broader prototypes, backend experiments, architecture plans and review workflows. This new standalone sample was authored for public technical demonstration using synthetic inputs and must not be taken as a release of the original app or of client material.

## License

MIT; see LICENSE.
