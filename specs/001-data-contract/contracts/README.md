# Contracts: schema kiểm bằng máy cho dữ liệu luật

| File | Kiểm | Dùng cho |
|---|---|---|
| `document-meta.schema.json` | Một `{ten_file}.meta.json` / một dòng `manifest.jsonl` | Đội crawl, bộ kiểm tra |
| `relation.schema.json` | Một dòng `relations.jsonl` | Người/agent ghi quan hệ sửa đổi |
| `chunk.schema.json` | Một chunk sau khi parse | Ingestion (spec 002) |
| `common.schema.json` | Kiểu dùng chung: `doc_id`, `locator`, ngày, mã thành viên, `provenance` | — |

Schema chỉ kiểm được hình dạng. Các luật sau **phải** do bộ kiểm tra bằng code làm (spec FR):
- FR-004: `file_sha256` tính lại khớp file, không trùng hash/doc_id.
- FR-015: `provenance.evidence` có trong `evidence_file` (NFC, gộp khoảng trắng) và khớp giá trị.
- FR-017: trường quan hệ cấp văn bản sinh từ `relations.jsonl`, không lệch.
- FR-018: `het_hieu_luc_mot_phan` có quan hệ `repeals`/`replaces` nhắm vào vị trí cụ thể.
- FR-019: mã thành viên có trong file cấu hình.

Agent (Gemini trong Antigravity, Claude) ghi giá trị với `provenance.method = agent`, kèm câu trích nguyên văn. Giá trị đó
chỉ là đề xuất cho tới khi người duyệt điền `verified_by`.
