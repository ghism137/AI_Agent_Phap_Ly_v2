"""Made-up, schema-valid manifest and relation records for tests (no real legal text).

    from tests import fixtures_manifest as fm
    fm.write_jsonl(folder / "manifest.jsonl", [fm.document_meta(), fm.document_meta("02_2099_ND-CP")])
"""

from __future__ import annotations

import json
from pathlib import Path


def _quote(text: str, file_name: str) -> dict:
    return {"method": "file_text", "evidence": text, "evidence_file": file_name}


def document_meta(doc_id: str = "01_2099_ND-CP", **changes) -> dict:
    """One valid `manifest.jsonl` record of a fake decree; `changes` replaces top-level fields."""
    number = doc_id.replace("_", "/")
    file_name = f"{doc_id}__gia_lap.docx"
    meta = {
        "doc_id": doc_id,
        "official_number": number,
        "doc_type": "nghi_dinh",
        "issuer": "Cơ quan Giả Lập",
        "official_title": "Nghị định giả lập dùng cho kiểm thử",
        "short_name": "Nghị định giả lập",
        "issued_date": "2099-01-01",
        "valid_from": "2099-03-01",
        "valid_to": None,
        "status": "chua_xac_dinh",
        "status_checked_at": "2099-01-02",
        "domain": "chung",
        "groups": ["*"],
        "is_consolidated": False,
        "parent_doc_id": None,
        "source_url": "https://example.invalid/gia-lap",
        "source_site": "vbpl",
        "source_tier": 1,
        "retrieved_at": "2099-01-02T00:00:00Z",
        "file_name": file_name,
        "file_format": "docx",
        "file_sha256": "0" * 64,
        "crawler": "thanh-vien-gia",
        "provenance": {
            "official_number": _quote(f"Số giả lập: {number}", file_name),
            "issued_date": _quote("ngày 01 tháng 01 năm 2099", file_name),
            "valid_from": _quote("từ ngày 01 tháng 3 năm 2099", file_name),
        },
    }
    return meta | changes


def relation(relation_id: str = "0123456789abcdef", **changes) -> dict:
    """One valid `relations.jsonl` record between two fake decrees; `changes` replaces top-level fields."""
    record = {
        "relation_id": relation_id,
        "type": "amends",
        "source_doc_id": "02_2099_ND-CP",
        "source_locator": "d1",
        "target_doc_id": "01_2099_ND-CP",
        "target_locator": "d2k1",
        "effective_from": "2099-06-01",
        "provenance": _quote("Sửa đổi khoản giả lập của Nghị định giả lập", "02_2099_ND-CP__gia_lap.docx"),
    }
    return record | changes


def write_jsonl(path: Path, records: list[dict | str], *, newline: str = "\n", bom: bool = False) -> Path:
    """Write records one per line; a `str` record is written as it is (broken lines)."""
    lines = [r if isinstance(r, str) else json.dumps(r, ensure_ascii=False) for r in records]
    path.write_bytes((("\ufeff" if bom else "") + "".join(line + newline for line in lines)).encode("utf-8"))
    return path
