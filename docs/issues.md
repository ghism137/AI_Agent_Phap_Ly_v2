# Sổ vấn đề và nợ kỹ thuật

Mọi vấn đề, nợ kỹ thuật và câu hỏi chờ quyết nằm trên **GitHub Issues**: https://github.com/ghism137/tro-ly-luat-dan-su/issues, board
[Project "Trợ lý luật dân sự"](https://github.com/users/ghism137/projects/5). Quy trình cập nhật: skill `handoff`.

File này chỉ giữ bảng đổi mã `ISS-NNN` (dùng trong các handoff trước ngày 21/12/2026) sang số issue GitHub. Không thêm
dòng mới; vấn đề mới tạo thẳng trên GitHub.

- **Mức** (label và trường Priority): `P0` chặn MVP hoặc sai pháp lý · `P1` ảnh hưởng chất lượng/số đo · `P2` nhỏ, dọn
  dẹp. Khác với ưu tiên văn bản P0–P2 trong chuẩn crawl và ưu tiên user story trong spec.
- **Loại** (label): `data` · `code` · `decision` · `env` · `process` · `legacy`.
- **Issue cha** (label `epic`): [#1](https://github.com/ghism137/tro-ly-luat-dan-su/issues/1) dữ liệu lao động chưa sạch · [#14](https://github.com/ghism137/tro-ly-luat-dan-su/issues/14) câu hỏi thiết kế cần chốt ·
  [#15](https://github.com/ghism137/tro-ly-luat-dan-su/issues/15) nợ kỹ thuật từ bản trước.
- **Giữ:** tính từ các handoff (số handoff liên tiếp, khác ngày, ghi `carried`); ≥ 3 thì gắn label `stale`.

## Bảng đổi mã

| Mã cũ | GitHub | Vấn đề |
|---|---|---|
| ISS-001 | [#3](https://github.com/ghism137/tro-ly-luat-dan-su/issues/3) | Release lao động `phase1-febf5129f0e33d40` (`Data_Raw_n_Processing`): 46/61 văn bản có `issued_date`/`valid_fr… |
| ISS-002 | [#4](https://github.com/ghism137/tro-ly-luat-dan-su/issues/4) | **5** văn bản gắn nhãn "(mock)" (đính chính: trước ghi 2): NĐ 293/2025 (lương tối thiểu, P0), NĐ 374/2025 (BHT… |
| ISS-003 | [#5](https://github.com/ghism137/tro-ly-luat-dan-su/issues/5) | 216/258 nguồn không có `source_url` (42 nguồn có URL đều thuộc chinhphu.vn, bậc 1); 0 chunk có `valid_to`; chỉ… |
| ISS-004 | [#16](https://github.com/ghism137/tro-ly-luat-dan-su/issues/16) | Rerank CPU 80–100 s/câu: rà soát từng điều khoản hợp đồng vượt xa mục tiêu 2 phút |
| ISS-005 | [#17](https://github.com/ghism137/tro-ly-luat-dan-su/issues/17) | File gốc docx/pdf lưu trong git, Git LFS hay ngoài repo? (repo nay public) |
| ISS-006 | [#18](https://github.com/ghism137/tro-ly-luat-dan-su/issues/18) | Router miền: bỏ lọc cứng hay lọc mềm bằng điểm cộng? |
| ISS-007 | [#19](https://github.com/ghism137/tro-ly-luat-dan-su/issues/19) | Kiểm tra entailment cho khẳng định có số liệu: làm trong v2 hay để sau? |
| ISS-008 | [#20](https://github.com/ghism137/tro-ly-luat-dan-su/issues/20) | TTL phiên tài liệu bao lâu; lưu trong tiến trình hay Redis? |
| ISS-009 | [#21](https://github.com/ghism137/tro-ly-luat-dan-su/issues/21) | Tra cứu web: dịch vụ search lọc domain nào, hay API vbpl.vn? |
| ISS-010 | [#22](https://github.com/ghism137/tro-ly-luat-dan-su/issues/22) | OCR: mặc định VLM qua API (model nào) hay OCR cục bộ? |
| ISS-011 | [#23](https://github.com/ghism137/tro-ly-luat-dan-su/issues/23) | Store user memory (SQLite/Postgres); có cần nhiều người dùng? |
| ISS-012 | [#24](https://github.com/ghism137/tro-ly-luat-dan-su/issues/24) | Repo ngoài (thư mục cha `AI_Agent_Luật_Lao_Động`) có 606 file đã xóa chưa commit |
| ISS-013 | [#25](https://github.com/ghism137/tro-ly-luat-dan-su/issues/25) | Môi trường chạy chưa dựng: venv Python 3.12, `npm install` trong `fe/`, Docker daemon tắt, Qdrant/index, `be/.… |
| ISS-014 | [#26](https://github.com/ghism137/tro-ly-luat-dan-su/issues/26) | `TOOLS_V2`: số tháng BHTN + đã nhận trợ cấp > số tháng làm việc → rule ném `ValueError` thay vì hỏi lại |
| ISS-015 | [#27](https://github.com/ghism137/tro-ly-luat-dan-su/issues/27) | D43 bật mặc định trước khi đo: câu ngoài phạm vi có thể nhận "nội dung gần nhất" thay vì từ chối (vi phạm nguy… |
| ISS-016 | [#28](https://github.com/ghism137/tro-ly-luat-dan-su/issues/28) | QU: Q1 không nhận viết tắt "BLLĐ"/"BLDS" không kèm năm; Q2 chưa xử lý phủ định |
| ISS-017 | [#29](https://github.com/ghism137/tro-ly-luat-dan-su/issues/29) | HF02, HF06 không còn là held-out độc lập (đã xem trước khi sửa) |
| ISS-018 | [#30](https://github.com/ghism137/tro-ly-luat-dan-su/issues/30) | `legal_chunks_hybrid` dựng xong 26/10 nhưng chưa đo lượt nào; ColBERT (phương án B) chưa làm |
| ISS-019 | [#31](https://github.com/ghism137/tro-ly-luat-dan-su/issues/31) | `AGENTS.md` vẫn mô tả v1: tham chiếu `docs/` (bị ignore, không có trong repo), `mainV3`, tag/bundle v1 |
| ISS-020 | [#32](https://github.com/ghism137/tro-ly-luat-dan-su/issues/32) | Chưa rõ cơ chế Google AI Studio đẩy lên GitHub (chọn được nhánh? tạo repo riêng?) |
| ISS-021 | [#6](https://github.com/ghism137/tro-ly-luat-dan-su/issues/6) | Cả 61/61 văn bản trong release có `verification_status = verified`, kể cả 46 văn bản ngày giả và 5 văn bản moc… |
| ISS-022 | [#7](https://github.com/ghism137/tro-ly-luat-dan-su/issues/7) | Metadata cấp văn bản chỉ có 6 trường (`doc_id`, `doc_number`, `doc_type`, `issued_date`, `valid_from`, `title`… |
| ISS-023 | [#8](https://github.com/ghism137/tro-ly-luat-dan-su/issues/8) | Văn bản đã hết hiệu lực/bị thay thế nằm trong release mà không có `valid_to` nên sẽ bị áp như còn hiệu lực: BL… |
| ISS-024 | [#9](https://github.com/ghism137/tro-ly-luat-dan-su/issues/9) | Thiếu so với danh mục lao động file 4 mục 5: NĐ 283/2026 (xử phạt, **P0**), NĐ 337/2025 (HĐLĐ điện tử, P1), TT… |
| ISS-025 | [#10](https://github.com/ghism137/tro-ly-luat-dan-su/issues/10) | Cấu trúc và tên file chưa theo file 4 mục 3: chưa có `Data/van_ban/lao_dong/{loai}/`, `{so_hieu}__{ten-ngan}`, `.me… |
| ISS-026 | [#11](https://github.com/ghism137/tro-ly-luat-dan-su/issues/11) | `DATA/legal_forms/extra` (tk01–tk09: đơn xin nghỉ việc, HĐLĐ mẫu…) là mẫu tham khảo của bên thứ ba, chưa đối c… |
| ISS-027 | [#33](https://github.com/ghism137/tro-ly-luat-dan-su/issues/33) | Đã xóa dữ liệu Dân sự/Tố tụng dân sự chưa kiểm khỏi repo, nhưng `be/rules/dan_su/_common.py` (`LAW_SOURCE`) và… |
