# Data model: 012-retrieval-v2

Chunk: spec 001 `chunk.schema.json`, cách dựng ở spec 002 data-model §6. §7, §10, §11, §12 giữ số của spec 002 data-model; ở đây chỉ có phần lập chỉ mục và truy xuất.

## 7. Payload Qdrant (`legal_chunks_v2`)

`chunk_id`, `doc_id`, `content`, `official_number`, `short_name`, `official_title`, `doc_type`, `issuer`, `article`,
`article_title`, `clause`, `point`, `chapter`, `chapter_title`, `issued_date`, `valid_from`, `valid_to`, `status`, `domain`, `groups`,
`contract_types`, `source_url`, `consolidates`, `parent_chunk_id`, `char_start` (xếp các chunk của một Điều), `has_table`, `content_hash`, `chunk_method`,
`provision_roles`, `appendix_title`, `cross_refs`, `amended_by_ref` (để câu trả lời nêu được văn bản sửa đổi, tra `relations.jsonl` theo `relation_id`).
Payload index: `valid_from`, `valid_to` (datetime); `domain`, `doc_type`, `groups`, `contract_types`, `doc_id` (keyword).

## 10. Án lệ và bản án (FR-021)

- Collection riêng `precedent_chunks_v2`, payload như §7 cộng `part_role`, `is_precedent_holding`, `loai_an`, `linh_vuc`, `so_an_le`, `tu_khoa`.
- Truy xuất trả `PrecedentBundle` (thẻ, Nội dung án lệ, Nhận định, Quyết định; Nội dung vụ án khi bước gọi yêu cầu) theo `doc_id` của chunk khớp.
- Bản án công bố dùng chung collection, phân biệt bằng `doc_type`; không có thẻ và Nội dung án lệ; khi xếp hạng, bản án đứng sau án lệ (trọng số do eval chọn).

## 11. Giải đáp vướng mắc (đợt sau, T063)

Collection `guidance_chunks_v2`, payload như §7 cộng `part_role`, `linh_vuc`, loại phần.

## 12. Chọn chunk khi nhiều văn bản nói cùng một quy định (FR-007)

Lọc theo hiệu lực tại `as_of` trước, rồi chọn trong từng nhóm `dang_hieu_luc`, `sap_hieu_luc` (FR-004). Vị trí giao nhau: spec 002 research R14.

| Trường hợp | Nhận biết | Kết quả |
|---|---|---|
| Văn bản gốc và VBHN | `consolidates` của VBHN là `doc_id` văn bản gốc | Còn cả hai ở vị trí giao nhau thì lấy VBHN |
| Văn bản sửa đổi và VBHN đã gộp nó | Quan hệ của văn bản sửa đổi có trong `amended_by_ref` của chunk VBHN | Chunk VBHN đã có trong kết quả thì bỏ chunk của văn bản sửa đổi nói về cùng chỗ sửa (R14) |
| Nhiều VBHN của cùng văn bản gốc | Cùng `consolidates` | Ở vị trí giao nhau lấy VBHN có `issued_date` mới nhất có chunk đúng nhóm. VBHN mới gộp phần sửa đổi chưa có hiệu lực thì chỉ các Khoản bị sửa mang nhãn `sap_hieu_luc` (spec 002 research R12); chữ đang áp dụng lấy từ VBHN trước hoặc văn bản gốc. Không so ngày ban hành của VBHN với `as_of` (chủ dự án chốt 2026-12-25, #93) |

## 13. Kết quả truy xuất

| Trường | Ý nghĩa |
|---|---|
| Payload của chunk | §7 |
| `hieu_luc` | `dang_hieu_luc` hoặc `sap_hieu_luc`; tính lúc truy xuất theo `as_of`, không lưu trong kho (FR-004) |
| `thieu_ban_hien_hanh` | `true` khi kho không có chữ đang áp dụng ở vị trí giao nhau (FR-035) |
