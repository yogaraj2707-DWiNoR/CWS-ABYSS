# Add approved-document-only fact lookup

## Summary

- Adds a 5,000-record structured index extracted from the 29 uploaded DOCX files, with a separate 29-file approved-source allowlist.
- Connects the existing `POST /information/ask` flow to a deterministic lookup over that approved index. The answer path no longer searches general active documents or sends unapproved text to the LLM.
- Returns source evidence with the original DOCX filename, CWS Record ID, observation date, GBIF ID, and GBIF occurrence reference.
- Returns the exact fallback `No supported fact found in the approved documents.` when there is no supported match.
- Adds tests for supported facts, source references, common-name lookup, unapproved-document exclusion, unrelated queries, the exact fallback, and the API service integration.

## Evidence examples

- `Common Woodshrike` → record `CWS0001`, scientific name `Tephrodornis pondicerianus pondicerianus (Gmelin, 1789)`, location `Sinhagad Valley, Pune, Maharashtra`, observation date `2026-01-14`; source `CWS_Records_1_to_50.docx`, GBIF ID `3034438331`.
- `Karnataka` → 697 matching records in the approved corpus; the endpoint returns the first 20 by default and includes the total match count.
- `population of Mars` → `No supported fact found in the approved documents.`
- Test fixture record from `unapproved_notes.docx` → excluded because its filename is not present in `approved_documents.txt`; query returns the exact fallback.

## Verification

- `10 passed` for `tests/test_approved_fact_lookup.py` and `tests/test_information_service.py`.
- Corpus validation: 29 DOCX files, 5,000 unique continuous record IDs (`CWS0001`–`CWS5000`), and no missing required fields.
- Rebuilt the index from the approved manifest and confirmed the record payload exactly matches the committed JSON index.
