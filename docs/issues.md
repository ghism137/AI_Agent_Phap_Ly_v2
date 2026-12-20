# Sổ vấn đề và nợ kỹ thuật

**Nơi theo dõi chính là GitHub Issues:** https://github.com/ghism137/tro-ly-luat-dan-su/issues. Issue đã chuyển lên
GitHub chỉ còn một dòng đổi mã ở cuối file này; mọi cập nhật, thảo luận, đóng/mở làm trên GitHub. Các dòng còn trong
bảng "Đang mở" chưa được chuyển (đang chờ thảo luận) và vẫn theo quy trình của skill `handoff`.

- **Mức** (label và trường Priority trên Project "Trợ lý luật dân sự"): `P0` chặn MVP hoặc sai pháp lý · `P1` ảnh hưởng
  chất lượng/số đo · `P2` nhỏ, dọn dẹp. (Thang cũ P1/P2/P3 đổi thành P0/P1/P2 ngày 20/12/2026. Khác với ưu tiên văn bản
  P0–P2 trong chuẩn crawl và ưu tiên user story trong spec.)
- **Loại** (label): `data` · `code` · `decision` · `env` · `process` · `legacy` (cột Loại `v1` ở dưới tương ứng `legacy`).
- **Trạng thái:** `open` · `scheduled` (đã thành task trong spec) · `accepted` (quyết không sửa, có lý do) · `closed`.
- **Giữ:** số handoff liên tiếp issue bị `carried` mà không có tiến triển. **Giữ ≥ 3: phải `scheduled` hoặc `accepted`**
  (trên GitHub: gắn label `stale`).

## Đang mở

| ID | Mức | Loại | Vấn đề | Spec | Mở ở | Xem lần cuối | Giữ | Trạng thái | Hướng xử lý |
|---|---|---|---|---|---|---|---|---|---|
| ISS-004 | P0 | decision | Rerank CPU 80–100 s/câu: rà soát từng điều khoản hợp đồng vượt xa mục tiêu 2 phút | 007 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Chọn: GPU thuê (`RERANK_URL`), reranker qua API, hoặc bỏ rerank ở bước rà soát |
| ISS-005 | P1 | decision | File gốc docx/pdf lưu trong git, Git LFS hay ngoài repo? (repo nay public) | 001 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 001 |
| ISS-006 | P1 | decision | Router miền: bỏ lọc cứng hay lọc mềm bằng điểm cộng? | 002 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 002 |
| ISS-007 | P1 | decision | Kiểm tra entailment cho khẳng định có số liệu: làm trong v2 hay để sau? | 004 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 004 |
| ISS-008 | P2 | decision | TTL phiên tài liệu bao lâu; lưu trong tiến trình hay Redis? | 005 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | `/speckit-clarify` spec 005 |
| ISS-009 | P2 | decision | Tra cứu web: dịch vụ search lọc domain nào, hay API vbpl.vn? | 008 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Sau MVP |
| ISS-010 | P2 | decision | OCR: mặc định VLM qua API (model nào) hay OCR cục bộ? | 009 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Sau MVP |
| ISS-011 | P2 | decision | Store user memory (SQLite/Postgres); có cần nhiều người dùng? | 010 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Sau MVP |
| ISS-012 | P1 | decision | Repo ngoài (thư mục cha `AI_Agent_Luật_Lao_Động`) có 606 file đã xóa chưa commit | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Chủ dự án quyết: commit việc xóa, khôi phục, hay bỏ repo ngoài |
| ISS-013 | P1 | env | Môi trường chạy chưa dựng: venv Python 3.12, `npm install` trong `fe/`, Docker daemon tắt, Qdrant/index, `be/.env` | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Làm khi spec 001–003 ổn định |
| ISS-014 | P1 | v1 | `TOOLS_V2`: số tháng BHTN + đã nhận trợ cấp > số tháng làm việc → rule ném `ValueError` thay vì hỏi lại | 006 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Kiểm còn tái hiện trên `main` không; nếu còn, thành task spec 006 |
| ISS-015 | P0 | v1 | D43 bật mặc định trước khi đo: câu ngoài phạm vi có thể nhận "nội dung gần nhất" thay vì từ chối (vi phạm nguyên tắc I) | 004 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đo bằng harness spec 003; xử lý trong spec 004 |
| ISS-016 | P2 | v1 | QU: Q1 không nhận viết tắt "BLLĐ"/"BLDS" không kèm năm; Q2 chưa xử lý phủ định | 002 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đưa vào bộ câu eval spec 003 trước khi sửa |
| ISS-017 | P2 | v1 | HF02, HF06 không còn là held-out độc lập (đã xem trước khi sửa) | 003 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Spec 003: tách lại bộ held-out |
| ISS-018 | P1 | v1 | `legal_chunks_hybrid` dựng xong 26/10 nhưng chưa đo lượt nào; ColBERT (phương án B) chưa làm | 003 | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Đo trong harness spec 003 trước khi quyết |
| ISS-019 | P2 | process | `AGENTS.md` vẫn mô tả v1: tham chiếu `docs/` (bị ignore, không có trong repo), `mainV3`, tag/bundle v1 | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Viết lại cho v2 sau khi spec 001–003 chốt |
| ISS-020 | P1 | process | Chưa rõ cơ chế Google AI Studio đẩy lên GitHub (chọn được nhánh? tạo repo riêng?) | — | 2026-12-20-01 | 2026-12-20-02 | 0 | open | Chủ dự án kiểm; cập nhật `.Agent/rules/branching.md` mục 3 |
| ISS-027 | P1 | code | Đã xóa dữ liệu Dân sự/Tố tụng dân sự chưa kiểm khỏi repo, nhưng `be/rules/dan_su/_common.py` (`LAW_SOURCE`) và `be/legal_tools/citations.py` vẫn ghi nguồn `DATA/Dan_Su/luat/91_2015_QH13_296215.docx`; index Qdrant cũ (nếu khôi phục) vẫn chứa 6 lĩnh vực | 002 | 2026-12-20-02 | 2026-12-20-02 | 0 | open | Khi BLDS được crawl lại vào `chung/`, đổi nguồn theo `doc_id`; không khôi phục index cũ |

## Đã đóng

| ID | Mức | Vấn đề | Đóng ở | Bằng chứng |
|---|---|---|---|---|

## Đã chuyển lên GitHub

| Mã cũ | GitHub | Vấn đề |
|---|---|---|
| ISS-001 | [#3](https://github.com/ghism137/tro-ly-luat-dan-su/issues/3) | Release lao động `phase1-febf5129f0e33d40` (`Data_Raw_n_Processing`): 46/61 văn bản có `issued_date`/`valid_fr… |
| ISS-002 | [#4](https://github.com/ghism137/tro-ly-luat-dan-su/issues/4) | **5** văn bản gắn nhãn "(mock)" (đính chính: trước ghi 2): NĐ 293/2025 (lương tối thiểu, P0), NĐ 374/2025 (BHT… |
| ISS-003 | [#5](https://github.com/ghism137/tro-ly-luat-dan-su/issues/5) | 216/258 nguồn không có `source_url` (42 nguồn có URL đều thuộc chinhphu.vn, bậc 1); 0 chunk có `valid_to`; chỉ… |
| ISS-021 | [#6](https://github.com/ghism137/tro-ly-luat-dan-su/issues/6) | Cả 61/61 văn bản trong release có `verification_status = verified`, kể cả 46 văn bản ngày giả và 5 văn bản moc… |
| ISS-022 | [#7](https://github.com/ghism137/tro-ly-luat-dan-su/issues/7) | Metadata cấp văn bản chỉ có 6 trường (`doc_id`, `doc_number`, `doc_type`, `issued_date`, `valid_from`, `title`… |
| ISS-023 | [#8](https://github.com/ghism137/tro-ly-luat-dan-su/issues/8) | Văn bản đã hết hiệu lực/bị thay thế nằm trong release mà không có `valid_to` nên sẽ bị áp như còn hiệu lực: BL… |
| ISS-024 | [#9](https://github.com/ghism137/tro-ly-luat-dan-su/issues/9) | Thiếu so với danh mục lao động file 4 mục 5: NĐ 283/2026 (xử phạt, **P0**), NĐ 337/2025 (HĐLĐ điện tử, P1), TT… |
| ISS-025 | [#10](https://github.com/ghism137/tro-ly-luat-dan-su/issues/10) | Cấu trúc và tên file chưa theo file 4 mục 3: chưa có `DATA_v2/lao_dong/{loai}/`, `{so_hieu}__{ten-ngan}`, `.me… |
| ISS-026 | [#11](https://github.com/ghism137/tro-ly-luat-dan-su/issues/11) | `DATA/legal_forms/extra` (tk01–tk09: đơn xin nghỉ việc, HĐLĐ mẫu…) là mẫu tham khảo của bên thứ ba, chưa đối c… |

Issue cha: [#1 Data về luật lao động chưa sạch](https://github.com/ghism137/tro-ly-luat-dan-su/issues/1).
