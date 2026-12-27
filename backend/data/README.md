# Approved wildlife fact corpus

`approved_wildlife_records.json` is a searchable, structured extraction from the 29 DOCX files supplied for Task 4 and confirmed by the user as the complete, officially approved document set.

- Total records: **5,000** (`CWS0001` through `CWS5000`)
- Source DOCX files: **29**
- Every record retains its original DOCX filename, CWS record ID, scientific name, location, observation date, GBIF occurrence ID, and a GBIF occurrence reference. The source heading is retained as `common_name` when it differs from the scientific name.
- The corpus manifest is the allowlist. A record is searchable only when its `source_document` is listed in `approved_documents` and the corpus has `approval_status: APPROVED`.
- Original DOCX files are not duplicated in this repository; the structured data is the search index derived from them.

The runtime lookup is deterministic and uses the indexed record fields directly. It does not send indexed text to an LLM or use outside sources to formulate facts.

`approved_documents.txt` is the explicit 29-file allowlist used when rebuilding the index. To rebuild it, run `scripts/build_approved_fact_index.py` (from the repository root) with the extracted DOCX folder, this manifest, and an output path. The builder refuses missing files, duplicate record IDs, missing required fields, or a non-contiguous CWS record-ID sequence.

The repository contains mirrored `backend/` and `CWS_Backend_Package/` application trees. The lookup module is mirrored in both locations; the JSON corpus is stored once under `backend/data/`. The mirrored package resolves that shared corpus through a fallback path.
