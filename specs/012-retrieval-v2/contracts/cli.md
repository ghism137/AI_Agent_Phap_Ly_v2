# CLI contract: lập chỉ mục và truy xuất v2

Chạy trong `be/`. Lệnh sinh file chunk: `specs/002-ingestion-v2/contracts/cli.md`.

## Lập chỉ mục

| Lệnh | Việc |
|---|---|
| `python -m ingestion.indexer ingestion_v2_output.json --collection legal_chunks_v2` | Kiểm đầu vào (FR-036), embed + upsert (dùng lại `indexer.py`; tham số `--collection` đã có, thêm payload v2) |

## Truy xuất

`Retriever.search(..., as_of: date | None)`: khi `AS_OF_FILTER=1` và `as_of` có giá trị, thêm bộ lọc hiệu lực
(research R13) và, khi `as_of` không trước ngày hỏi, trả thêm nhóm `sap_hieu_luc` trong `UPCOMING_MONTHS` tháng kể từ ngày hỏi (mặc định 12); mỗi kết quả có `hieu_luc`, `valid_from`. `as_of = None` khi bật công tắc nghĩa là hôm nay. CLI `python -m retrieval.retriever --as-of YYYY-MM-DD`.

| Biến môi trường | Mặc định | Việc |
|---|---|---|
| `AS_OF_FILTER` | tắt | Lọc theo `as_of` (research R13) |
| `UPCOMING_MONTHS` | 12 | Cửa sổ của nhóm `sap_hieu_luc` |
| `UPCOMING_K` | chọn khi làm T027 | Số chunk tối đa của nhóm `sap_hieu_luc` |
| `DOMAIN_SOFT_FILTER` | tắt | Lọc lĩnh vực mềm (research R22) |
| `DOMAIN_BOOST`, `COMMON_K` | đo ở T061 | Mức cộng điểm; số chunk tối đa của nhóm `chung` |
