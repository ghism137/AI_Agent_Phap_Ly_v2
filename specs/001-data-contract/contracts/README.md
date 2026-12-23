# Contracts: schema kiểm bằng máy cho dữ liệu luật

| File | Kiểm | Dùng cho |
|---|---|---|
| `document-meta.schema.json` | Một `{ten_file}.meta.json` / một dòng `manifest.jsonl` | Đội crawl, bộ kiểm tra |
| `relation.schema.json` | Một dòng `relations.jsonl` | Người/agent ghi quan hệ sửa đổi |
| `chunk.schema.json` | Một chunk sau khi parse | Ingestion (spec 002) |
| `precedent.schema.json` | Trường `precedent` của meta khi `doc_type = an_le` | Án lệ (FR-022 đến FR-025) |
| `court-decision.schema.json` | Bản án/quyết định của Tòa: trường `judgment` (`doc_type = ban_an`) và `precedent.nguon_an_le.quyet_dinh` | Bản án công bố (FR-027), án lệ |
| `guidance.schema.json` | Trường `guidance` của meta khi `doc_type = giai_dap` | Giải đáp vướng mắc (FR-026) |
| `common.schema.json` | Kiểu dùng chung: `doc_id`, `locator`, `catalog_id` (tiền tố LD/HN/DD/CH, AL, GD, BA: FR-028), `case_type`, `area`, `legal_ref`, ngày, mã thành viên, `provenance` | — |

Schema chỉ kiểm được hình dạng. Các luật sau **phải** do bộ kiểm tra bằng code làm (spec FR):
- FR-004: `file_sha256` tính lại khớp file, không trùng hash/doc_id.
- FR-015: `provenance.evidence` có trong `evidence_file` (NFC, gộp khoảng trắng) và khớp giá trị.
- FR-017: trường quan hệ cấp văn bản sinh từ `relations.jsonl`, không lệch.
- FR-018: `het_hieu_luc_mot_phan` có quan hệ `repeals`/`replaces` nhắm vào vị trí cụ thể.
- FR-019: mã thành viên có trong file cấu hình.
- FR-023: mỗi dòng `an_le.csv` có `download_status = da_duyet` có đúng một văn bản `doc_type = an_le` trong manifest, và ngược lại. Dòng chưa tải, đang xử lý hoặc `viec_can_lam = Không tải - bỏ qua` không phải lỗi, chỉ đếm trong báo cáo độ phủ. Với văn bản đã có: `precedent.so_an_le` khớp `official_number`; `valid_from` = `precedent.ngay_ap_dung`.

Agent (Gemini trong Antigravity, Claude) ghi giá trị với `provenance.method = agent`, kèm câu trích nguyên văn. Giá trị đó
chỉ là đề xuất cho tới khi người duyệt điền `verified_by`.
