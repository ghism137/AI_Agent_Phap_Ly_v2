# CLI contract: `python -m intake` và ingestion v2

Chạy trong `be/`. Đường gốc dữ liệu: `be/data_paths.py` `data_root()` (mặc định `Data/` cạnh repo, biến `DATA_ROOT`; thư mục con qua `catalog_dir()`, `inbox_dir()`, `work_dir()`, `docs_dir()`; không có thì mã thoát 2). Mọi lệnh B1, B2, B4 chạy offline,
xác định, chạy lại an toàn (FR-018). Mã thoát: `0` xong, `1` có văn bản dừng hoặc còn mục `block`, `2` lỗi dùng lệnh.

| Lệnh | Việc | Ghi |
|---|---|---|
| `python -m intake b1 <id…>\|--all` | Nhận file từ `nhap/{nhom}/{id}.*`, gồm thư mục con của `quy_pham/` (dòng `download_status = da_tai`; dòng `bo_qua` không bao giờ chạy, FR-028) | `xu_ly/{id}/intake.json`, bản chép file đã đặt tên trong `xu_ly/{id}/` |
| `python -m intake b2 <id…>\|--all` | Trích chữ, tách cấu trúc, trích trường có quy luật | `xu_ly/{id}/text.md`, `structure.json` |
| `python -m intake b4 <id…>\|--all` | Kiểm đề xuất B3 + đối chiếu danh mục, trang nguồn đã lưu (nếu có) | `xu_ly/{id}/report.json`, `report.md` |
| `python -m intake run <id…>\|--all` | B1 → B2; nếu đã có `proposed.*` thì B4 | như trên |
| `python -m intake status [--all]` | Bảng `id \| bước \| dừng vì \| số mục block/warn \| cần chạy lại` | không ghi |
| `python -m intake review <id>` | In các mục của `report.json`, tạo `review.json` mẫu nếu chưa có | `xu_ly/{id}/review.json` (mẫu) |
| `python -m intake approve <id> --by <tên>` | B5: ghép, kiểm lại, ghi kết quả (data-model mục 5) | `.meta.json`, `manifest.jsonl`, `relations.jsonl`, `catalog.csv`, `xu_ly/bao_cao_hieu_luc.csv` (khi `status` đổi) |
| `python -m intake coverage` | Báo cáo độ phủ danh mục theo lĩnh vực, nhóm, `download_status` (spec 001 FR-009) | không ghi |

B3 không có lệnh: agent chạy skill `intake-b3 <id>` (spec 002 FR-015).

Lỗi `approve` (không ghi gì): `--by` trùng `assignee`, `review.json` thiếu quyết định
cho mục `block`, mục `structure_error` thiếu `note` hoặc không phải `accept`, `report_sha256` không khớp `report.json` hiện tại, kiểm lại vẫn còn mục `block`.

## Ingestion v2

| Lệnh | Việc |
|---|---|
| `python -m ingestion.v2_chunker [--out ingestion_v2_output.json]` | Đọc `manifest.jsonl`, `relations.jsonl`, `contract_requirements.json`; sinh chunk đạt `chunk.schema.json`; ghi IngestReport |
| `python -m ingestion.indexer ingestion_v2_output.json --collection legal_chunks_v2` | Embed + upsert (dùng lại `indexer.py`; tham số `--collection` đã có, thêm payload v2) |

## Truy xuất

`Retriever.search(..., as_of: date | None)`: khi `AS_OF_FILTER=1` và `as_of` có giá trị, thêm bộ lọc hiệu lực
(research R13) và, khi `as_of` không trước ngày hỏi, trả thêm nhóm `sap_hieu_luc` trong `UPCOMING_MONTHS` tháng kể từ ngày hỏi (mặc định 12); mỗi kết quả có `hieu_luc`, `valid_from`. `as_of = None` khi bật công tắc nghĩa là hôm nay. CLI `python -m retrieval.retriever --as-of YYYY-MM-DD`.
