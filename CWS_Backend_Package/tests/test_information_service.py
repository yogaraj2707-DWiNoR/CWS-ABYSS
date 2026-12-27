from app.services.information_service import InformationService


def test_information_question_flow_uses_approved_lookup(monkeypatch):
    expected = {
        "answer": "Found 1 matching record in the approved documents.",
        "facts": [{"fact": "A fact from the approved corpus."}],
        "sources": [{"document_name": "CWS_Records_1_to_50.docx"}],
        "verification_status": "APPROVED_DOCUMENT_MATCH",
    }

    class FakeApprovedFactLookup:
        def answer_question(self, question):
            assert question == "CWS0001"
            return expected

    monkeypatch.setattr(
        "app.services.information_service.ApprovedFactLookup",
        FakeApprovedFactLookup,
    )

    # Bypass the DB-backed constructor: the fact-answering path must use the
    # approved corpus and does not need the general document repository.
    service = InformationService.__new__(InformationService)
    assert service.answer_question(question="CWS0001") == expected
