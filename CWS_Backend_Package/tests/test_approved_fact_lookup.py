import json

import pytest

from app.search.approved_fact_lookup import (
    UNKNOWN_ANSWER,
    ApprovedFactLookup,
)


@pytest.fixture
def approved_corpus(tmp_path):
    corpus = {
        "approval_status": "APPROVED",
        "approved_documents": ["CWS_Records_1_to_50.docx"],
        "records": [
            {
                "record_id": "CWS0001",
                "scientific_name": "Tephrodornis pondicerianus pondicerianus (Gmelin, 1789)",
                "common_name": "Common Woodshrike",
                "location": "Sinhagad Valley, Pune, Maharashtra",
                "observation_date": "2026-01-14",
                "gbif_id": "3034438331",
                "source_document": "CWS_Records_1_to_50.docx",
                "document_date": "2026-01-20",
                "original_link": "https://drive.google.com/file/d/test-cws-records-1/view",
                "source_link": "https://www.gbif.org/occurrence/3034438331",
            },
            {
                "record_id": "CWS9999",
                "scientific_name": "Panthera tigris",
                "location": "Assam",
                "observation_date": "2025-12-01",
                "gbif_id": "9999999999",
                "source_document": "unapproved_notes.docx",
                "document_date": "2025-12-02",
                "original_link": "https://drive.google.com/file/d/test-unapproved/view",
                "source_link": "https://www.gbif.org/occurrence/9999999999",
            },
        ],
    }
    path = tmp_path / "approved_records.json"
    path.write_text(json.dumps(corpus), encoding="utf-8")
    return path


def test_supported_record_returns_fact_evidence_and_source(approved_corpus):
    result = ApprovedFactLookup(approved_corpus).answer_question("CWS0001")

    assert result["answer"] == "Found 1 matching record in the approved documents."
    assert len(result["facts"]) == 1
    fact = result["facts"][0]
    assert "Common Woodshrike" in fact["fact"]
    assert "Tephrodornis pondicerianus" in fact["fact"]
    assert "Sinhagad Valley, Pune, Maharashtra" in fact["evidence"]
    assert fact["source"]["document_name"] == "CWS_Records_1_to_50.docx"
    assert fact["source"]["document_date"] == "2026-01-20"
    assert fact["source"]["original_link"] == "https://drive.google.com/file/d/test-cws-records-1/view"
    assert fact["source"]["source_link"] == fact["source"]["original_link"]
    assert fact["source"]["gbif_id"] == "3034438331"
    assert fact["source"]["approval_status"] == "APPROVED"


def test_common_name_search_returns_the_source_heading(approved_corpus):
    result = ApprovedFactLookup(approved_corpus).answer_question("Common Woodshrike")

    assert len(result["facts"]) == 1
    assert result["facts"][0]["source"]["record_id"] == "CWS0001"
    assert "Common Woodshrike" in result["facts"][0]["evidence"]


def test_location_search_returns_only_matching_approved_records(approved_corpus):
    result = ApprovedFactLookup(approved_corpus).answer_question("Which species were recorded in Maharashtra?")

    assert result["facts"]
    assert all(
        "Maharashtra" in fact["evidence"]
        for fact in result["facts"]
    )


def test_unapproved_document_is_never_searched(approved_corpus):
    result = ApprovedFactLookup(approved_corpus).answer_question("CWS9999")

    assert result["answer"] == UNKNOWN_ANSWER
    assert result["facts"] == []
    assert result["sources"] == []


def test_unrelated_query_uses_exact_required_fallback(approved_corpus):
    result = ApprovedFactLookup(approved_corpus).answer_question("What is the population of Mars?")

    assert result["answer"] == "I do not know"
    assert result["facts"] == []
    assert result["sources"] == []
    assert result["verification_status"] == "NO_EVIDENCE"


@pytest.mark.parametrize("missing_field", ["document_date", "original_link"])
def test_missing_document_metadata_returns_exact_unknown(approved_corpus, missing_field):
    corpus = json.loads(approved_corpus.read_text(encoding="utf-8"))
    corpus["records"][0].pop(missing_field)
    approved_corpus.write_text(json.dumps(corpus), encoding="utf-8")

    result = ApprovedFactLookup(approved_corpus).answer_question("CWS0001")

    assert result["answer"] == "I do not know"
    assert result["facts"] == []
    assert result["sources"] == []
    assert result["verification_status"] == "NO_EVIDENCE"


def test_blank_question_is_rejected(approved_corpus):
    with pytest.raises(ValueError, match="Question cannot be empty"):
        ApprovedFactLookup(approved_corpus).answer_question("   ")


def test_non_approved_corpus_fails_closed(tmp_path):
    path = tmp_path / "not_approved.json"
    path.write_text(
        json.dumps({"approval_status": "PENDING", "approved_documents": [], "records": []}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="not marked APPROVED"):
        ApprovedFactLookup(path)


def test_bundled_corpus_has_all_approved_records_and_sources():
    lookup = ApprovedFactLookup()

    assert len(lookup._corpus["approved_documents"]) == 29
    # The current 5,000-record corpus has no document_date or original_link
    # fields. It must therefore fail closed instead of treating the GBIF link
    # or observation date as source-document evidence.
    assert lookup._corpus["records"] == []

    result = lookup.answer_question("Common Woodshrike")
    assert result["answer"] == "I do not know"
    assert result["facts"] == []
    assert result["sources"] == []
    assert result["verification_status"] == "NO_EVIDENCE"


def test_location_lookup_reports_total_when_results_are_limited():
    result = ApprovedFactLookup().answer_question("Karnataka", limit=5)

    assert result["result_count"] == 5
    assert result["total_matches"] == 697
    assert result["has_more"] is True
    assert "Showing 5 of 697" in result["answer"]
