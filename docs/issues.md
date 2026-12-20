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
| ISS-001 | P1 | data | Release lao động `phase1-febf5129f0e33d40` (`Data_Raw_n_Processing`): 46/61 văn bản có `issued_date`/`valid_from` giả `2020-01-01` và tiêu đề chung ("Văn bản 02/2025/NĐ-CP"); chỉ 15/61 có ngày thật | 001 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Hỏi chủ dự án nguồn metadata thật; nếu không có thì crawl lại theo file 4. Bộ kiểm tra spec 001 phải chặn giá trị giả |
| ISS-002 | P1 | data | **5** văn bản gắn nhãn "(mock)" (đính chính: trước ghi 2): NĐ 293/2025 (lương tối thiểu, P0), NĐ 374/2025 (BHTN, P0), Luật Việc làm 74/2025 (P0), NĐ 219/2025, NĐ 188/2025; tổng 320 chunk. Nội dung trông như văn bản thật, chưa rõ nhãn mock áp cho nội dung hay chỉ metadata | 001 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đối chiếu từng văn bản với vbpl.vn/Công báo; thay bằng bản tải từ nguồn bậc 1 hoặc loại khỏi release |
| ISS-003 | P1 | data | 216/258 nguồn không có `source_url` (42 nguồn có URL đều thuộc chinhphu.vn, bậc 1); 0 chunk có `valid_to`; chỉ 31 quan hệ sửa đổi/thay thế đã kiểm | 001, 002 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Ràng buộc bắt buộc trong spec 001; người crawl bổ sung |
| ISS-004 | P1 | decision | Rerank CPU 80–100 s/câu: rà soát từng điều khoản hợp đồng vượt xa mục tiêu 2 phút | 007 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Chọn: GPU thuê (`RERANK_URL`), reranker qua API, hoặc bỏ rerank ở bước rà soát |
| ISS-005 | P2 | decision | File gốc docx/pdf lưu trong git, Git LFS hay ngoài repo? (repo nay public) | 001 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 001 |
| ISS-006 | P2 | decision | Router miền: bỏ lọc cứng hay lọc mềm bằng điểm cộng? | 002 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 002 |
| ISS-007 | P2 | decision | Kiểm tra entailment cho khẳng định có số liệu: làm trong v2 hay để sau? | 004 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 004 |
| ISS-008 | P3 | decision | TTL phiên tài liệu bao lâu; lưu trong tiến trình hay Redis? | 005 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 005 |
| ISS-009 | P3 | decision | Tra cứu web: dịch vụ search lọc domain nào, hay API vbpl.vn? | 008 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Sau MVP |
| ISS-010 | P3 | decision | OCR: mặc định VLM qua API (model nào) hay OCR cục bộ? | 009 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Sau MVP |
| ISS-011 | P3 | decision | Store user memory (SQLite/Postgres); có cần nhiều người dùng? | 010 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Sau MVP |
| ISS-012 | P2 | decision | Repo ngoài (thư mục cha `AI_Agent_Luật_Lao_Động`) có 606 file đã xóa chưa commit | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Chủ dự án quyết: commit việc xóa, khôi phục, hay bỏ repo ngoài |
| ISS-013 | P2 | env | Môi trường chạy chưa dựng: venv Python 3.12, `npm install` trong `fe/`, Docker daemon tắt, Qdrant/index, `be/.env` | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Làm khi spec 001–003 ổn định |
| ISS-014 | P2 | v1 | `TOOLS_V2`: số tháng BHTN + đã nhận trợ cấp > số tháng làm việc → rule ném `ValueError` thay vì hỏi lại | 006 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Kiểm còn tái hiện trên `main` không; nếu còn, thành task spec 006 |
| ISS-015 | P1 | v1 | D43 bật mặc định trước khi đo: câu ngoài phạm vi có thể nhận "nội dung gần nhất" thay vì từ chối (vi phạm nguyên tắc I) | 004 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đo bằng harness spec 003; xử lý trong spec 004 |
| ISS-016 | P3 | v1 | QU: Q1 không nhận viết tắt "BLLĐ"/"BLDS" không kèm năm; Q2 chưa xử lý phủ định | 002 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đưa vào bộ câu eval spec 003 trước khi sửa |
| ISS-017 | P3 | v1 | HF02, HF06 không còn là held-out độc lập (đã xem trước khi sửa) | 003 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Spec 003: tách lại bộ held-out |
| ISS-018 | P2 | v1 | `legal_chunks_hybrid` dựng xong 26/10 nhưng chưa đo lượt nào; ColBERT (phương án B) chưa làm | 003 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đo trong harness spec 003 trước khi quyết |
| ISS-019 | P3 | process | `AGENTS.md` vẫn mô tả v1: tham chiếu `docs/` (bị ignore, không có trong repo), `mainV3`, tag/bundle v1 | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Viết lại cho v2 sau khi spec 001–003 chốt |
| ISS-020 | P2 | process | Chưa rõ cơ chế Google AI Studio đẩy lên GitHub (chọn được nhánh? tạo repo riêng?) | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Chủ dự án kiểm; cập nhật `.Agent/rules/branching.md` mục 3 |
| ISS-021 | P1 | data | Cả 61/61 văn bản trong release có `verification_status = verified`, kể cả 46 văn bản ngày giả và 5 văn bản mock: trạng thái xác minh hiện không mang thông tin | 001 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Spec 001: `verified_by` chỉ được điền khi qua checklist file 4 mục 10; tính lại trạng thái cho toàn bộ release |
| ISS-022 | P1 | data | Metadata cấp văn bản chỉ có 6 trường (`doc_id`, `doc_number`, `doc_type`, `issued_date`, `valid_from`, `title`); thiếu 17/21 trường bắt buộc của file 4 mục 9: `issuer`, `official_title`, `short_name`, `valid_to`, `status`, `status_checked_at`, `domain`, `groups`, `is_consolidated`, `source_url`, `source_site`, `source_tier`, `retrieved_at`, `file_sha256`, `crawler`, `verified_by`… | 001 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Lập bảng ánh xạ trường cũ → mới; bổ sung phần thiếu từ trang nguồn |
| ISS-023 | P1 | data | Văn bản đã hết hiệu lực/bị thay thế nằm trong release mà không có `valid_to` nên sẽ bị áp như còn hiệu lực: BLLĐ 10/2012, Luật BHXH 58/2014, NĐ 115/2015, TT 59/2015, Luật Việc làm 38/2013, NĐ 28/2015, Luật Công đoàn 12/2012, NĐ 191/2013, NĐ 12/2022, NĐ 74/2024 (xác minh), NĐ 152/2020 và 70/2023 (xác minh phạm vi); QĐ 23/2021/QĐ-TTg phải loại khỏi kho (file 4 mục 5) | 001, 002 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Ghi `status`, `valid_to`, `replaced_by` theo vbpl.vn; loại QĐ 23/2021 |
| ISS-024 | P2 | data | Thiếu so với danh mục lao động file 4 mục 5: NĐ 283/2026 (xử phạt, **P0**), NĐ 337/2025 (HĐLĐ điện tử, P1), TT 12/2025/TT-BNV (P1), TT 26/2025/TT-BNV (P2), Luật Công đoàn 50/2024 (P2), NĐ 105/2026 (P2). Bộ luật Lao động cần kiểm có phải VBHN mới nhất | 001 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Giao người crawl theo file 4; NĐ 283/2026 làm trước |
| ISS-025 | P2 | data | Cấu trúc và tên file chưa theo file 4 mục 3: chưa có `DATA_v2/lao_dong/{loai}/`, `{so_hieu}__{ten-ngan}`, `.meta.json`, `manifest.jsonl`; trong repo có tên như `VBPLHN2026.docx`, `145_2020_ND-CP_459400.docx` (hậu tố số có thể là mã của trang nguồn, cần xác định trang nào) | 001 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Script chuyển đổi sang cấu trúc mới, giữ file gốc; ghi mã trang nguồn vào `source_doc_id` |
| ISS-026 | P2 | data | `DATA/legal_forms/extra` (tk01–tk09: đơn xin nghỉ việc, HĐLĐ mẫu…) là mẫu tham khảo của bên thứ ba, chưa đối chiếu pháp lý, nguồn không thuộc bậc 1–2 | 001, 011 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Thay bằng mẫu ban hành kèm văn bản (vd TT 10/2020) hoặc gắn nhãn "tham khảo" và loại khỏi trích dẫn |
| ISS-027 | P2 | code | Đã xóa dữ liệu Dân sự/Tố tụng dân sự chưa kiểm khỏi repo, nhưng `be/rules/dan_su/_common.py` (`LAW_SOURCE`) và `be/legal_tools/citations.py` vẫn ghi nguồn `DATA/Dan_Su/luat/91_2015_QH13_296215.docx`; index Qdrant cũ (nếu khôi phục) vẫn chứa 6 lĩnh vực | 002 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Khi BLDS được crawl lại vào `chung/`, đổi nguồn theo `doc_id`; không khôi phục index cũ |

## Đã đóng

| ID | Mức | Vấn đề | Đóng ở | Bằng chứng |
|---|---|---|---|---|
