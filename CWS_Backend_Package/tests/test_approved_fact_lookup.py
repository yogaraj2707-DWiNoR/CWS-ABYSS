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
                "source_link": "https://www.gbif.org/occurrence/3034438331",
            },
            {
                "record_id": "CWS9999",
                "scientific_name": "Panthera tigris",
                "location": "Assam",
                "observation_date": "2025-12-01",
                "gbif_id": "9999999999",
                "source_document": "unapproved_notes.docx",
                "source_link": "https://www.gbif.org/occurrence/9999999999",
            },
        ],
    }
    path = tmp_path / "approved_records.json"
    path.write_text(json.dumps(corpus), encoding="utf-8")
    (tmp_path / "approved_documents.txt").write_text(
        "CWS_Records_1_to_50.docx\\n", encoding="utf-8"
    )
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
    assert fact["source"]["gbif_id"] == "3034438331"
    assert fact["source"]["approval_status"] == "APPROVED"
    assert fact["source"]["document_name"] in ApprovedFactLookup(approved_corpus)._corpus["approved_documents"]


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

    assert result["answer"] == "No supported fact found in the approved documents."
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
    assert len(lookup._corpus["records"]) == 5000

    result = lookup.answer_question("Common Woodshrike")
    assert result["facts"][0]["source"]["document_name"] == "CWS_Records_1_to_50.docx"
    assert result["facts"][0]["source"]["record_id"] == "CWS0001"
    assert result["facts"][0]["source"]["gbif_id"] == "3034438331"


def test_location_lookup_reports_total_when_results_are_limited():
    result = ApprovedFactLookup().answer_question("Karnataka", limit=5)

    assert result["result_count"] == 5
    assert result["total_matches"] == 697
    assert result["has_more"] is True
    assert "Showing 5 of 697" in result["answer"]


def test_manifest_mismatch_fails_closed(approved_corpus):
    manifest = approved_corpus.with_name("approved_documents.txt")
    manifest.write_text("different_document.docx\\n", encoding="utf-8")

    with pytest.raises(ValueError, match="manifest does not match"):
        ApprovedFactLookup(approved_corpus)


def test_answer_contains_only_allowlisted_sources(approved_corpus):
    lookup = ApprovedFactLookup(approved_corpus)
    result = lookup.answer_question("Common Woodshrike")

    approved = lookup._corpus["approved_documents"]
    assert result["facts"]
    assert all(
        fact["source"]["document_name"] in approved
        for fact in result["facts"]
    )
    assert all(
        source["document_name"] in approved
        for source in result["sources"]
    )
