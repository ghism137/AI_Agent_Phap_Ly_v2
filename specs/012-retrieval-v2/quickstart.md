# Quickstart: kiểm 012-retrieval-v2 chạy đúng

Lệnh chạy trong `be/`. Chuẩn bị và test offline như `specs/002-ingestion-v2/quickstart.md` mục 1. Bước dưới đây cần Qdrant và BGE-M3 trên VM GCP (#35), và file chunk đã qua
spec 002.

| Bộ test offline | Chứng minh |
|---|---|
| `tests/test_retriever.py` (thêm ca) | Bộ lọc `as_of` dựng đúng; tắt công tắc thì như cũ; VBHN thắng văn bản gốc ở vị trí giao nhau; lọc lĩnh vực mềm |
| `tests/test_qdrant_store_v2.py`, `tests/test_indexer_v2.py` | Payload và payload index; kiểm đầu vào; xóa chunk cũ trước khi ghi |
| `tests/test_contract_requirements.py`, `tests/test_precedent_bundle.py` | Checklist không lặp, kèm mức độ; gói án lệ đủ phần |

1. Index vào `legal_chunks_v2`; collection `legal_chunks` không đổi (`python -m retrieval.checksum legal_chunks` trước và sau).
2. `AS_OF_FILTER=1 python -m retrieval.retriever --collection legal_chunks_v2 --as-of 2026-12-20 "<câu hỏi về NĐ 12/2022>"`:
   không có chunk của NĐ 12/2022; `--as-of 2025-06-01`: được phép có (User Story 1).
3. `python eval/run_retrieval.py` (thêm tham số collection ở T028) trên `legal_chunks_v2`: độ phủ Điều top-5 không dưới 43/45 (SC-004); bộ câu hỏi văn bản đã bị thay:
   stale rate 0 (SC-003). Ghi số đo vào `STATE.md`.
