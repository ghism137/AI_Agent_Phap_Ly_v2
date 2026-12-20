# Sổ vấn đề và nợ kỹ thuật

Mọi vấn đề, nợ kỹ thuật và câu hỏi chờ quyết đều có một dòng ở đây. Handoff chỉ ghi hành động trên ID, không ghi
vấn đề bằng văn xuôi. Quy trình cập nhật: skill `handoff` (`.Agent/skills/handoff/SKILL.md`).

- **Mức:** P1 chặn MVP hoặc sai pháp lý · P2 ảnh hưởng chất lượng/số đo · P3 nhỏ, dọn dẹp.
- **Loại:** `data` · `code` · `decision` (chờ chủ dự án quyết) · `env` · `process` · `v1` (nợ mang từ v1).
- **Trạng thái:** `open` · `scheduled` (đã thành task trong spec) · `accepted` (quyết không sửa, có lý do) · `closed`.
- **Giữ:** số handoff liên tiếp issue bị `carried` mà không có tiến triển. **Giữ ≥ 3: phải `scheduled` hoặc `accepted`.**
- **Mở ở / Xem lần cuối:** ID handoff (`YYYY-MM-DD-NN`), file trong `docs/handoffs/`.

## Đang mở

| ID | Mức | Loại | Vấn đề | Spec | Mở ở | Xem lần cuối | Giữ | Trạng thái | Hướng xử lý |
|---|---|---|---|---|---|---|---|---|---|
| ISS-001 | P1 | data | Release `phase1-febf5129f0e33d40`: 46/61 văn bản lao động có `issued_date`/`valid_from` giả `2020-01-01` và tiêu đề chung ("Văn bản 02/2025/NĐ-CP") | 001 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Hỏi chủ dự án nguồn metadata thật; nếu không có thì crawl lại theo file 4. Bộ kiểm tra spec 001 phải chặn giá trị giả |
| ISS-002 | P1 | data | 2 văn bản đánh dấu "(mock)" trong release: NĐ 219/2025, Luật Việc làm 74/2025 | 001 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Thay bằng văn bản thật hoặc loại khỏi release |
| ISS-003 | P2 | data | Chỉ 42/258 nguồn có `source_url`; 0 chunk có `valid_to`; 31 quan hệ đã kiểm | 001, 002 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Ràng buộc bắt buộc trong spec 001; người crawl bổ sung |
| ISS-004 | P1 | decision | Rerank CPU 80–100 s/câu: rà soát từng điều khoản hợp đồng vượt xa mục tiêu 2 phút | 007 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Chọn: GPU thuê (`RERANK_URL`), reranker qua API, hoặc bỏ rerank ở bước rà soát |
| ISS-005 | P2 | decision | File gốc docx/pdf lưu trong git, Git LFS hay ngoài repo? (repo nay public) | 001 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | `/speckit-clarify` spec 001 |
| ISS-006 | P2 | decision | Router miền: bỏ lọc cứng hay lọc mềm bằng điểm cộng? | 002 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | `/speckit-clarify` spec 002 |
| ISS-007 | P2 | decision | Kiểm tra entailment cho khẳng định có số liệu: làm trong v2 hay để sau? | 004 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | `/speckit-clarify` spec 004 |
| ISS-008 | P3 | decision | TTL phiên tài liệu bao lâu; lưu trong tiến trình hay Redis? | 005 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | `/speckit-clarify` spec 005 |
| ISS-009 | P3 | decision | Tra cứu web: dịch vụ search lọc domain nào, hay API vbpl.vn? | 008 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Sau MVP |
| ISS-010 | P3 | decision | OCR: mặc định VLM qua API (model nào) hay OCR cục bộ? | 009 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Sau MVP |
| ISS-011 | P3 | decision | Store user memory (SQLite/Postgres); có cần nhiều người dùng? | 010 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Sau MVP |
| ISS-012 | P2 | decision | Repo ngoài (thư mục cha `AI_Agent_Luật_Lao_Động`) có 606 file đã xóa chưa commit | — | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Chủ dự án quyết: commit việc xóa, khôi phục, hay bỏ repo ngoài |
| ISS-013 | P2 | env | Môi trường chạy chưa dựng: venv Python 3.12, `npm install` trong `fe/`, Docker daemon tắt, Qdrant/index, `be/.env` | — | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Làm khi spec 001–003 ổn định |
| ISS-014 | P2 | v1 | `TOOLS_V2`: số tháng BHTN + đã nhận trợ cấp > số tháng làm việc → rule ném `ValueError` thay vì hỏi lại | 006 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Kiểm còn tái hiện trên `main` không; nếu còn, thành task spec 006 |
| ISS-015 | P1 | v1 | D43 bật mặc định trước khi đo: câu ngoài phạm vi có thể nhận "nội dung gần nhất" thay vì từ chối (vi phạm nguyên tắc I) | 004 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Đo bằng harness spec 003; xử lý trong spec 004 |
| ISS-016 | P3 | v1 | QU: Q1 không nhận viết tắt "BLLĐ"/"BLDS" không kèm năm; Q2 chưa xử lý phủ định | 002 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Đưa vào bộ câu eval spec 003 trước khi sửa |
| ISS-017 | P3 | v1 | HF02, HF06 không còn là held-out độc lập (đã xem trước khi sửa) | 003 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Spec 003: tách lại bộ held-out |
| ISS-018 | P2 | v1 | `legal_chunks_hybrid` dựng xong 26/10 nhưng chưa đo lượt nào; ColBERT (phương án B) chưa làm | 003 | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Đo trong harness spec 003 trước khi quyết |
| ISS-019 | P3 | process | `AGENTS.md` vẫn mô tả v1: tham chiếu `docs/` (bị ignore, không có trong repo), `mainV3`, tag/bundle v1 | — | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Viết lại cho v2 sau khi spec 001–003 chốt |
| ISS-020 | P2 | process | Chưa rõ cơ chế Google AI Studio đẩy lên GitHub (chọn được nhánh? tạo repo riêng?) | — | 2026-12-20-01 | 2026-12-20-01 | 0 | open | Chủ dự án kiểm; cập nhật `.Agent/rules/branching.md` mục 3 |

## Đã đóng

| ID | Mức | Vấn đề | Đóng ở | Bằng chứng |
|---|---|---|---|---|
