# Spec v2: mục lục và thứ tự làm

Bản nháp 20/12/2026, sinh từ `../Doc_for_v2` (file 1–5) và constitution `.specify/memory/constitution.md`.
Mỗi spec đi theo: `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement`.

| Spec | Nội dung | Mã file 3 | Bước | Phụ thuộc | Người/agent gợi ý |
|---|---|---|---|---|---|
| [001-data-contract](001-data-contract/spec.md) | Chuẩn file 4, bộ kiểm tra, chuyển dữ liệu lao động | D1, D2, D5 | 1 | — | Opus high (schema) → implementer |
| [002-ingestion-v2](002-ingestion-v2/spec.md) | Nhập văn bản tải tay; hiệu lực, định danh, chunk có ngữ cảnh, dedup, thẻ `contract_types` | D1–D4, D7 | 1 | 001 | Opus high → implementer |
| [003-eval-harness](003-eval-harness/spec.md) | Trace chi phí, baseline, bộ cài lỗi/PII/injection/E8 | E1–E5, E8 | 1 | — (song song) | implementer; bộ dữ liệu eval: Antigravity |
| [004-citation-integrity](004-citation-integrity/spec.md) | Trích dẫn theo `chunk_id`, resolver viện dẫn, errata, xung đột | file 5 | 1 | 002, 012 | Opus high (logic pháp lý) |
| [005-document-session](005-document-session/spec.md) | Upload, tách điều khoản, che PII, chống injection | U1–U3, S1–S5 | 1 | 003 (bộ PII) | implementer; UI upload: Antigravity |
| [006-numeric-check](006-numeric-check/spec.md) | Tra soát số liệu | T1–T4 | 2 | 004, 005 | implementer |
| [007-contract-review](007-contract-review/spec.md) | Rà soát, giả thuyết có căn cứ | R1–R5 | 3 | 012 (D7), 004, 005 | Opus high → implementer |
| [008-validity-web-check](008-validity-web-check/spec.md) | Tra cứu web kiểm tra hiệu lực | W1–W7 | 4 | 001 (domain), 003 | implementer |
| [009-ocr-vlm](009-ocr-vlm/spec.md) | Ảnh/scan | O1–O3 | 4 | 005 | implementer |
| [010-user-memory](010-user-memory/spec.md) | Memory cá nhân hóa | M1–M5 | 4 | 007 | implementer; UI: Antigravity |
| [011-contract-generation](011-contract-generation/spec.md) | Sinh hợp đồng | G1–G5 | 5 | 006, 007, 010 | Opus high → implementer |
| [012-retrieval-v2](012-retrieval-v2/spec.md) | Lập chỉ mục, truy xuất theo `as_of`, chọn VBHN, lọc lĩnh vực mềm, checklist theo loại hợp đồng, gói án lệ (tách từ 002 ngày 26/12/2026) | D1–D3, D7 (phần truy xuất) | 1 | 002 | Opus high → implementer |

MVP đề xuất: 001–007 và 012 cho **hợp đồng lao động**. 008–011 làm sau khi MVP qua gate. Spec 012 đánh số sau cùng nhưng làm ngay sau 002.

## Câu hỏi còn mở ([NEEDS CLARIFICATION])

| Spec | Câu hỏi |
|---|---|
| 004 | Kiểm tra entailment cho khẳng định có số liệu: làm trong v2 hay để sau? |
| 005 | TTL phiên bao lâu; lưu trong tiến trình hay Redis? |
| 007 | Rerank: GPU thuê (`RERANK_URL`), reranker qua API, hay bỏ rerank ở bước rà soát? |
| 008 | Dịch vụ search có lọc domain nào, hay API vbpl.vn? |
| 010 | Store memory (SQLite/Postgres) và có cần nhiều người dùng không? |
| 012 | Lấy thời điểm từ câu hỏi (#97); thông tư, nghị định đứng trước luật (#95)? |
