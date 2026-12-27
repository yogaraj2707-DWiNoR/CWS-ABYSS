"""Build the approved CWS wildlife fact index from the original DOCX files.

Example:
    python scripts/build_approved_fact_index.py \
        --source-dir /path/to/extracted_cws_docx \
        --output backend/data/approved_wildlife_records.json \
        --manifest backend/data/approved_documents.txt
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List

from docx import Document


def parse_document(path: Path) -> List[Dict[str, str]]:
    records: List[Dict[str, str]] = []
    current = None
    pending_heading = None

    for paragraph in Document(path).paragraphs:
        line = paragraph.text.strip()
        if not line:
            continue

        if line.startswith("Record ID:"):
            if current:
                records.append(current)
            current = {
                "record_id": line.split(":", 1)[1].strip(),
                "source_document": path.name,
                "_record_heading": pending_heading,
            }
            pending_heading = None
            continue

        if current and ":" in line:
            key, value = line.split(":", 1)
            current[key.strip().lower().replace(" ", "_")] = value.strip()
        elif ":" not in line:
            pending_heading = line

    if current:
        records.append(current)

    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()

    approved_documents = [
        line.strip()
        for line in args.manifest.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not approved_documents:
        raise SystemExit("The approved-document manifest is empty.")
    if len(set(approved_documents)) != len(approved_documents):
        raise SystemExit("The approved-document manifest contains duplicates.")

    available = {path.name: path for path in args.source_dir.rglob("*.docx")}
    missing = [name for name in approved_documents if name not in available]
    if missing:
        raise SystemExit(f"Approved DOCX files are missing: {', '.join(missing)}")

    records = []
    for filename in approved_documents:
        records.extend(parse_document(available[filename]))

    ids = [record.get("record_id") for record in records]
    if len(ids) != len(set(ids)):
        raise SystemExit("Duplicate CWS Record IDs found; refusing to build the index.")

    for record in records:
        required = ("record_id", "scientific_name", "location", "observation_date", "gbif_id")
        missing_fields = [field for field in required if not record.get(field)]
        if missing_fields:
            raise SystemExit(
                f"{record.get('record_id', '<unknown>')} is missing: {', '.join(missing_fields)}"
            )
        record["source_link"] = (
            f"https://www.gbif.org/occurrence/{record['gbif_id']}"
        )

    def record_number(record: Dict[str, str]) -> int:
        return int(re.sub(r"\D", "", record["record_id"]))

    for record in records:
        heading = record.pop("_record_heading", None)
        if heading and heading.casefold() != record.get("scientific_name", "").casefold():
            record["common_name"] = heading

    records.sort(key=record_number)
    expected_ids = [f"CWS{i:04d}" for i in range(1, len(records) + 1)]
    if [record["record_id"] for record in records] != expected_ids:
        raise SystemExit("CWS Record IDs are not a continuous sequence starting at CWS0001.")

    corpus = {
        "corpus_id": "cws-approved-wildlife-records",
        "approval_status": "APPROVED",
        "approval_basis": "The user confirmed that the supplied CWS document set is the complete officially approved source set for this task.",
        "record_count": len(records),
        "approved_documents": approved_documents,
        "records": records,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(corpus, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Built {len(records)} records from {len(approved_documents)} approved DOCX files: {args.output}"
    )


if __name__ == "__main__":
    main()
