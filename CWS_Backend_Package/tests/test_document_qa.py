
import json
from types import SimpleNamespace

from app.ai.document_qa import DocumentQAService, UNKNOWN_ANSWER


class FakeAIService:
    """Provides controlled AI responses for testing."""

    def __init__(self, claims):
        self.claims = claims

    def generate_json_response(self, prompt, system_instruction):
        return SimpleNamespace(
            success=True,
            content=json.dumps({"claims": self.claims}),
            error=None,
        )


def create_service(claims):
    """Create the QA service without connecting to the real AI."""
    service = DocumentQAService.__new__(DocumentQAService)
    service.ai_service = FakeAIService(claims)
    return service


def sample_document():
    return {
        "id": 101,
        "title": "Wildlife Observation Report",
        "extracted_text": (
            "The Common Woodshrike was recorded "
            "in Sinhagad Valley, Pune, Maharashtra."
        ),
        "drive_modified_at": "2026-12-12T14:42:04",
        "google_drive_url": "https://example.com/original-document",
    }


def test_supported_answer_includes_source_date_and_link():
    document = sample_document()

    service = create_service([
        {
            "fact": "The Common Woodshrike was recorded in Sinhagad Valley.",
            "evidence_quote": (
                "The Common Woodshrike was recorded "
                "in Sinhagad Valley, Pune, Maharashtra."
            ),
            "document_id": 101,
            "page_number": None,
        }
    ])

    result = service.answer_question(
        "Where was the Common Woodshrike recorded?",
        [document],
    )

    assert result["answer"] != UNKNOWN_ANSWER
    assert len(result["facts"]) == 1
    assert result["facts"][0]["source"]["document_name"] == (
        "Wildlife Observation Report"
    )
    assert result["facts"][0]["source"]["document_date"] == (
        "2026-12-12T14:42:04"
    )
    assert result["facts"][0]["source"]["source_link"] == (
        "https://example.com/original-document"
    )


def test_no_documents_returns_exact_unknown_answer():
    service = create_service([])

    result = service.answer_question(
        "What is the population of this species?",
        [],
    )

    assert result["answer"] == "I do not know"
    assert result["facts"] == []
    assert result["sources"] == []


def test_unsupported_question_returns_exact_unknown_answer():
    service = create_service([])

    result = service.answer_question(
        "What is the population of tigers in India?",
        [sample_document()],
    )

    assert result["answer"] == UNKNOWN_ANSWER
    assert result["facts"] == []
    assert result["verification_status"] == "NO_VERIFIED_EVIDENCE"


def test_unmatched_evidence_quote_is_rejected():
    service = create_service([
        {
            "fact": "The species was found in Bengaluru.",
            "evidence_quote": "The species was found in Bengaluru.",
            "document_id": 101,
            "page_number": None,
        }
    ])

    result = service.answer_question(
        "Where was the species found?",
        [sample_document()],
    )

    assert result["answer"] == UNKNOWN_ANSWER
    assert result["facts"] == []


def test_claim_with_unknown_document_id_is_rejected():
    service = create_service([
        {
            "fact": "A wildlife observation was recorded.",
            "evidence_quote": (
                "The Common Woodshrike was recorded "
                "in Sinhagad Valley, Pune, Maharashtra."
            ),
            "document_id": 999,
            "page_number": None,
        }
    ])

    result = service.answer_question(
        "What was recorded?",
        [sample_document()],
    )

    assert result["answer"] == UNKNOWN_ANSWER
    assert result["facts"] == []


def test_empty_question_is_rejected():
    service = create_service([])

    try:
        service.answer_question("", [sample_document()])
        assert False, "Expected ValueError for empty question"
    except ValueError as error:
        assert str(error) == "Question cannot be empty."
