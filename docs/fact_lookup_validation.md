# Task 4 — approved-document fact lookup validation

## Approved source set

The index is built from the 29 DOCX files listed in `backend/data/approved_documents.txt`. The submitted set contains 5,000 unique CWS records, with IDs running from `CWS0001` through `CWS5000`. The 1–1,395 batches and the master `CWS_New_3605_Final.docx` (records 1,396–5,000) were parsed and checked for duplicate IDs, missing required fields, and gaps in the ID sequence.

The approval allowlist is not inferred from the filename. The user explicitly confirmed that these uploaded documents are the complete officially approved source set for this task. At runtime, a record is usable only if its source filename is in the corpus `approved_documents` allowlist.

## Examples

### Supported fact

**Query:** `Common Woodshrike`

**Answer:** `Found 1 matching record in the approved documents.`

**Returned fact:** Record `CWS0001` lists Common Woodshrike (*Tephrodornis pondicerianus pondicerianus* (Gmelin, 1789)) at Sinhagad Valley, Pune, Maharashtra on `2026-01-14`.

**Source:** `CWS_Records_1_to_50.docx`, record `CWS0001`, GBIF occurrence ID `3034438331` ([GBIF occurrence](https://www.gbif.org/occurrence/3034438331)).

### Location lookup

**Query:** `Karnataka`

The index contains **697** matching records. The API returns the first 20 by default and reports the total match count; each returned fact includes its own source document, CWS record ID, observation date, and GBIF occurrence reference.

### Unsupported / unrelated fact

**Query:** `population of Mars`

**Answer:** `No supported fact found in the approved documents.`

The result contains an empty `facts` list and an empty `sources` list.

### Unapproved material

The unit test adds a record from `unapproved_notes.docx` to a test corpus without adding that filename to the approved manifest. A query for that record returns the exact fallback above. The unapproved record is excluded before search, even though it is present in the JSON fixture.

## Test evidence

Run from `backend/`:

```bash
PYTHONPATH=. pytest -q tests/test_approved_fact_lookup.py tests/test_information_service.py
```

Expected result for the committed test set: `10 passed`.

The corpus builder also verifies all manifest files are present, that the required record fields exist, that record IDs are unique and continuous, and that the rebuilt record payload matches the indexed corpus.

