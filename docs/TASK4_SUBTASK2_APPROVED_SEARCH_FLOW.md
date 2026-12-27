# Task 4 – Subtask 2: Approved-Document Search Flow

## Requirement covered

A staff user searches the selected CWS wildlife-record sample. The system may return a fact only when the matching record belongs to an approved source document. An unsupported query or a record from an unapproved document returns no facts and no sources.

## Runtime flow

```text
User question
    |
    v
InformationService.answer_question()
    |
    v
ApprovedFactLookup.answer_question()
    |
    v
Load approved_wildlife_records.json
    |
    +--> Require corpus approval_status == "APPROVED"
    |
    +--> Read backend/data/approved_documents.txt
    |
    +--> Require manifest filenames == corpus approved_documents
    |       Otherwise: stop with an error (fail closed)
    |
    v
Keep records only when source_document is in the allowlist
and required fact fields are present
    |
    v
Match the query against the filtered records only
    |
    +--> No match: facts=[], sources=[], verification_status=NO_EVIDENCE
    |
    v
Build each fact from the matched record fields
and attach its source document, record ID and provenance
```

## Key implementation

File: `backend/app/search/approved_fact_lookup.py`

At corpus load, the implementation checks the corpus approval status and compares the JSON allowlist with the separately maintained text manifest:

```python
if corpus.get("approval_status") != "APPROVED":
    raise ValueError("Fact lookup corpus is not marked APPROVED.")

manifest_path = path.with_name("approved_documents.txt")
if not manifest_path.is_file():
    raise FileNotFoundError(
        f"Approved-document allowlist was not found: {manifest_path}"
    )

manifest_documents = {
    line.strip()
    for line in manifest_path.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.lstrip().startswith("#")
}
corpus_documents = set(corpus.get("approved_documents") or [])

if not manifest_documents or manifest_documents != corpus_documents:
    raise ValueError(
        "Approved-document manifest does not match the corpus allowlist."
    )
```

The records are then filtered before search:

```python
if (
    isinstance(record, dict)
    and record.get("source_document") in approved_documents
    and record.get("record_id")
    and record.get("scientific_name")
    and record.get("location")
    and record.get("observation_date")
    and record.get("gbif_id")
):
    safe_records.append(record)
```

The query loop checks the allowlist again before matching. This is a second guard: a record whose source is not approved cannot be selected to create a fact.

The information service uses this lookup directly:

```python
return ApprovedFactLookup().answer_question(question)
```

## Test evidence

The test fixture contains two records:
- `CWS0001` from `CWS_Records_1_to_50.docx`, which is in the approved manifest.
- `CWS9999` from `unapproved_notes.docx`, which is deliberately not in the manifest.

The supported-query test checks that the returned fact and source identify the approved document. The unapproved-source test checks that querying `CWS9999` returns the fallback with empty facts and sources:

```python
def test_unapproved_document_is_never_searched(approved_corpus):
    result = ApprovedFactLookup(approved_corpus).answer_question("CWS9999")

    assert result["answer"] == UNKNOWN_ANSWER
    assert result["facts"] == []
    assert result["sources"] == []
```

A separate test changes the manifest so it no longer matches the corpus and verifies that lookup stops with a validation error rather than searching an ambiguous source set.

## Run the tests

From the `backend/` directory:

```bash
PYTHONPATH=. pytest -q tests/test_approved_fact_lookup.py tests/test_information_service.py
```

The tests are automated assertions; do not describe them as passing until the command has actually been run and its output recorded.

## Scope

This change makes the approved-source gate explicit and testable for Task 4 – Subtask 2. It does not claim to implement the later Subtask 3 requirement for source-document dates, original CWS Drive links, or the exact `I do not know` fallback.
