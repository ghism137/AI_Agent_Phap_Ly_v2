# Quickstart: kiểm 002-ingestion-v2 chạy đúng

Hướng dẫn chạy để chứng minh tính năng, không phải code. Lệnh chạy trong `be/` trừ khi ghi khác.

## 1. Chuẩn bị

- Python 3.12 hoặc 3.14, `uv`. Test offline như CI:
  `uv run --no-project --with-requirements <requirements đã lọc torch> python -m unittest discover -s tests`
  (xem `.github/workflows/ci.yml`).
- `.doc`: cần LibreOffice (`soffice` trong PATH); không có thì lưu lại thành `.docx` bằng Word trước khi thả vào inbox.
- Ingestion và truy xuất thật: Qdrant + BGE-M3 trên VM GCP (#35).

## 2. Test offline (CI)

| Bộ test | Chứng minh |
|---|---|
| `tests/test_intake_b1.py` | Đặt tên, `doc_id`, bản trùng, thiếu `source_url`, không có trang nguồn vẫn chạy, `.doc` khi không có `soffice`, PDF không lớp chữ dừng, inbox không bị sửa |
| `tests/test_intake_text.py` | docx → `text.md`: thứ tự đoạn, bảng Markdown, chú thích Word và chú thích dạng chữ |
| `tests/test_intake_structure.py` | locator, số Điều không tăng bị chặn tới khi có `accepted_issues` khớp đúng lỗi, ảnh trong Điều bị chặn, Điều `10a`, điểm `đ` → `dd` |
| `tests/test_intake_b4.py` | Câu trích không có trong file, giá trị không khớp, lệch danh mục, lệch trang nguồn (khi có), `status_unconfirmed`, `status_conflict`, quan hệ thiếu ngày, `relation_id` xác định |
| `tests/test_intake_b5.py` | Người duyệt = người tải bị từ chối, `review.json` cũ bị từ chối, `structure_error` thiếu `note` bị từ chối, ghi manifest/relations/catalog đúng, chạy lại không nhân đôi |
| `tests/test_ingestion_v2.py` | Chunk đạt schema, gộp tiêu đề, tách Điểm, bảng chỉ bị cắt giữa hai hàng, hiệu lực cấp chunk theo quan hệ, khử trùng |
| `tests/test_retriever.py` (thêm ca) | Bộ lọc `as_of` dựng đúng; tắt công tắc thì như cũ; VBHN thắng văn bản gốc cùng locator |

File docx mẫu cho test được sinh trong code test (zip WordprocessingML nhỏ), không commit văn bản luật thật.

## 3. Kiểm schema

Mọi file trong `specs/001-data-contract/contracts/` và `specs/002-ingestion-v2/contracts/` qua `check_schema`; ví dụ JSON
trong `.Agent/skills/intake-b3/SKILL.md` đạt `proposed-meta.schema.json` và `proposed-relation.schema.json`
(test trong `tests/test_intake_b4.py`).

## 4. Lô thử 5 văn bản (User Story 0, SC-005)

1. Người tải thả vào `Data/nhap/`: 1 VBHN có chú thích, 1 nghị định có phụ lục, 1 văn bản chỉ có PDF có lớp chữ, 1 file
   `.doc`, 1 bản trùng của một văn bản trong lô; một văn bản kèm trang nguồn `.html`, các văn bản còn lại không; đổi `download_status = da_tai`.
2. `python -m intake run --all` → `python -m intake status --all`.
   Mong đợi: bản trùng dừng ở B1 (`duplicate_of`), `.doc` có bản `.docx` trong `xu_ly/`, PDF có `text_source = pdf_text`,
   VBHN có chú thích trong `structure.json` và không còn trong nội dung đơn vị.
3. Trong Antigravity: `intake-b3 all`. Mong đợi: mỗi văn bản có `proposed.meta.json` và `proposed.relations.jsonl`.
4. Cài sẵn lỗi để kiểm B4: sửa một chữ trong một câu trích của `proposed.meta.json`; sửa `official_number` của một dòng
   danh mục. `python -m intake b4 --all`. Mong đợi: `evidence_not_found` và `catalog_mismatch` ở đúng văn bản.
5. Người duyệt (khác người tải): `python -m intake review <id>`, mở `source_url` xác nhận tình trạng hiệu lực, điền `review.json`, `python -m intake approve <id> --by m3`.
   Mong đợi: `.meta.json` đạt `document-meta.schema.json`, `manifest.jsonl` có một dòng, `catalog.csv` đổi `da_duyet`.
6. Chạy lại bước 2 và 5: không file, dòng nào bị nhân đôi; `git diff` các file đã commit không đổi.

## 5. Ingestion v2 và truy xuất (User Story 1–3, trên VM)

1. `python -m ingestion.v2_chunker` → xem `ingestion_v2_report.json`: 0 chunk chỉ tiêu đề, 0 trùng (SC-001), 100% có
   `article_title` với chunk có nhãn Điều (SC-002).
2. Index vào `legal_chunks_v2`; collection `legal_chunks` không đổi (so checksum trước/sau).
3. `AS_OF_FILTER=1 python -m retrieval.retriever --collection legal_chunks_v2 --as-of 2026-12-20 "<câu hỏi về NĐ 12/2022>"`:
   không có chunk của NĐ 12/2022; `--as-of 2025-06-01`: được phép có (User Story 1).
4. `python eval/run_retrieval.py` (thêm tham số collection; hiện script chỉ có `--mode`, `--cases`, `--out`) trên `legal_chunks_v2`: độ phủ Điều top-5 không dưới 43/45 (SC-004); bộ câu hỏi văn bản
   đã bị thay: stale rate 0 (SC-003). Ghi số đo vào `STATE.md`.
