---
id: 2026-12-23-01
prev: 2026-12-22-03-catalog-crawl-handoff.md
branch: ide/chore-handoff-1223 (worktree .worktrees/chore-handoff-1223)
spec: 001-data-contract, 002-ingestion-v2, 009-ocr-vlm
commits: 12180be..b0f48ff | PR #74–#80 đã vào main; PR #81, #82 đang mở
author: Claude Code (Opus)
---

# Handoff 2026-12-23-01: nguồn chính thống, xử lý trùng, chỉ chủ dự án merge

## 1. Mục tiêu phiên
Sửa spec 001, 002, 009 theo các quyết định 22–23/12, chuẩn bị danh mục và link để chủ dự án tải văn bản lao động,
siết quy trình duyệt PR.

## 2. Đã làm
**Đã vào `main`**
- PR #74, #76: thêm án lệ, giải đáp, bản án vào spec 001 và 002; sửa 8 điểm review.
- PR #75: `pypdf` 7.0.0 → 7.2.0.
- PR #77: spec 009 ghi quyết định về ảnh người dùng và giải đáp scan (#22).
- PR #78: không bắt buộc lưu trang nguồn `.html`; xử lý file trùng theo loại file và khoảng hiệu lực; chấp nhận mọi
  cổng `.gov.vn`, kể cả của tỉnh.
- PR #79: xóa cấu hình CodeRabbit.
- PR #80: `phapluat.gov.vn` là nguồn bậc 1 (mã `phapluat`).

**Đang mở, chờ chủ dự án merge** (CI xanh, không xung đột)
- PR #81 (`ide/fix-intake-provenance`): `source_url` chỉ nhận `https://`; schema khóa bậc theo từng mã nguồn; thêm mã
  `co_quan_nn`; T018, T021 mô tả cách kiểm tên miền; test chặn mã thành viên lọt vào repo.
- PR #82 (`ide/chore-owner-merge`): luật R-owner (agent không merge PR, không duyệt spec) và `.Agent/settings.json`
  chặn `gh pr merge`, `gh pr review`.

**Dữ liệu ngoài repo** (chi tiết ở `Data/danh_muc/LOG.md`)
- `catalog.csv`: bỏ cờ "KIỂM LINK" ở 5 dòng vbpl.vn.
- `giai_dap.csv`: 4 dòng chuyển sang nguồn `co_quan_nn`; chỉ GD-01-2016 còn cờ.
- Chuẩn crawl (file 4) lên 2.3.
- `Data/xu_ly/link_luat_lao_dong.html`: 73 dòng lao động có link đề xuất (28 cần tải, 45 đã có file, chỉ kiểm link).

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| CI trên `main` sau PR #80 | xanh | — |
| CI của PR #81, #82 (`backend-tests`, `secrets`, `commit-rules`) | xanh | — |
| `cd be; python -m unittest discover -s tests` (nhánh PR #81, trên máy) | 154 test, 2 lỗi do máy thiếu `python-docx`, 4 bỏ qua | — |
| Kiểm schema của spec 001 và 002, có ca đúng và sai về bậc nguồn | 14 schema đạt, 0 ca sai | — |
| Đếm dòng danh mục | `catalog` 247, `an_le` 65, `giai_dap` 15, `ban_an` 24 | `Data/danh_muc/` |

Chưa chạy, chưa kiểm:
- 73 link lao động lấy từ kết quả tìm kiếm, chưa ai mở; chưa ghi vào `catalog.csv`.
- Phần chặn lệnh trong `.Agent/settings.json` (PR #82) chưa thử.
- Code kiểm tên miền (B4, B5) chưa viết; PR #81 mới có schema và mô tả task.
- File 4 bản 2.3 chưa xem bản dựng trang.

## 4. Rà soát issue
`Giữ` tính theo số ngày handoff liên tiếp ghi `carried`. Trong lượt viết handoff này không có thao tác nào trên GitHub.
18 issue chạm mức `Giữ` 3 nên không được giữ tiếp; đề xuất bên dưới chờ chủ dự án quyết, label `stale` chưa gắn.

| ID | Hành động | Ghi chú |
|---|---|---|
| #1 | touched | Spec và bốn danh mục đã cập nhật (comment 23/12); chưa văn bản nào qua B1–B5 |
| #5 | touched | Hết cờ vbpl.vn; 73 link lao động chờ người mở kiểm |
| #8 | touched | Đã đếm lại `status` (comment 23/12); giá trị chưa đối chiếu nguồn |
| #9 | touched | Đã liệt kê phần còn thiếu (comment 23/12); LD-18 là P0, có link đề xuất |
| #10 | touched | `nhap/` chia theo danh mục; `.html` không còn bắt buộc (PR #78) |
| #22 | touched | Quyết định đã vào spec 009 (PR #77); còn chọn công cụ OCR |
| #3, #4, #6, #7 | carried (Giữ 2) | Dữ liệu cũ, thay bằng nhập lại qua B1–B5. Handoff 22/12 ghi 2; tính lại từ lần `touched` 21/12 thì khi đó là 1 |
| #15, #25 | carried (Giữ 2) | Chưa đụng; lần `touched` gần nhất là handoff 2026-12-22-01 |
| #68 | carried (Giữ 2) | Chờ VM để chạy thử |
| #16, #19, #20, #23 | quá hạn (Giữ 3) | Đã quyết 20/12, chưa chép vào spec 007, 004, 005, 010. Đề xuất: chép vào spec rồi đóng |
| #35 | quá hạn (Giữ 3) | Chủ dự án đã hoãn 22/12. Đề xuất: `scheduled` → specs/002 T029 |
| #18 | quá hạn (Giữ 3) | Đề xuất: chủ dự án chọn lọc cứng hay lọc mềm |
| #24 | quá hạn (Giữ 3) | Đề xuất: chủ dự án chọn cách xử lý 606 file |
| #32 | quá hạn (Giữ 3) | Đề xuất: đóng `not planned` nếu không còn dùng AI Studio |
| #11 | quá hạn (Giữ 3) | Đề xuất: đưa vào spec 011 khi lập task |
| #14 | quá hạn (Giữ 3) | Issue cha; đóng khi các câu hỏi con đóng |
| #27, #28, #29, #30, #39 | quá hạn (Giữ 3) | Đề xuất: đưa vào task khi lập plan cho spec 003 (#27 thêm spec 004, #39 thêm spec 007) |
| #36, #37, #38 | quá hạn (Giữ 3) | Hướng đã chốt ở `docs/plan.md` mục 3. Đề xuất: #37, #38 vào task của spec 007; #36 vào spec 003 |

**Đề xuất mở mới, chưa tạo:** (a) xung đột hiệu lực ở LD-39, LD-52, LD-67, LD-102; (b) bổ sung các VBHN mới tìm thấy và
thay LD-23; (c) tìm bản chính thống cho GD-01-2016; (d) hệ thống che PII riêng; (e) tài khoản GitHub không có quyền
admin cho agent.

## 5. Quyết định mới (chủ dự án, 23/12)
- **Merge và duyệt:** `main-guard` vẫn cần chủ dự án duyệt. Agent không merge PR, không duyệt PR, không đổi trạng thái
  spec, kể cả khi đã được đồng ý trong chat.
- **Review PR:** bỏ CodeRabbit; review chuyển sang một phiên agent riêng dùng skill `review-pr`.
- **Nguồn chính thống:** mọi cổng `.gov.vn`, `chinhphu.vn`, `vbpl.vn`, `quochoi.vn`; `phapluat.gov.vn` là bậc 1.
- **Trang của cơ quan nhà nước không có đuôi `.gov.vn`:** duyệt từng tên miền, mã `co_quan_nn`, bậc 2. Đã duyệt
  `tapchitoaan.vn`, `kiemsatcaobang.vn`.
- **Trang tư nhân** không được nhận; GD-01-2016 là ngoại lệ tạm, giữ cờ "KIỂM LINK".
- **Tạp chí, trang nghiên cứu luật:** chỉ để tham khảo, không làm `source_url` hay căn cứ pháp lý.
- **Ảnh người dùng** chỉ đọc bằng model tự host (spec 009, phương án A); che PII có thể thành hệ thống riêng.
- **Trang nguồn `.html`** chỉ lưu trong trường hợp đặc biệt.
- **Phân công tải:** chủ dự án tải LD, AL, BA, GD; thành viên khác tải HN, DD, CH.

## 6. Việc tiếp theo
1. Chủ dự án xem và merge #81, #82, rồi đọc để duyệt spec 001, 002 — bắt đầu từ: trang PR trên GitHub.
2. Chủ dự án mở kiểm link lao động, 4 dòng P0 trước (LD-02, LD-06, LD-03, LD-18), báo link sai; agent ghi link đúng vào
   `catalog.csv` — bắt đầu từ: `Data/xu_ly/link_luat_lao_dong.html`.
3. Khi `Data/nhap/` có 5–10 file: kiểm dạng file rồi đề xuất công cụ OCR — bắt đầu từ:
   `cd be; python -m intake.file_kind` (T056).

## 7. Phiên sau cần biết
- **Spec:** cả 11 spec còn Draft; merge PR sửa spec không phải là duyệt spec.
- **Merge:** PR mở bằng tài khoản chủ dự án nên GitHub không cho tự approve; chủ dự án merge trên web bằng ô bypass.
- **Trước khi push thêm vào một PR**, kiểm PR còn mở. Hôm nay một commit bị đẩy vào #78 sau khi đã merge, phải mở #80.
- **Văn bản cần kiểm phiên bản khi tải:** LD-23 có thể đã bị 40/VBHN-VPQH thay; LD-06, LD-13 có thể cũ hơn các sửa đổi
  năm 2026; link LD-48 chưa xác minh.
- **GD-01-2018** đang có link `http://`, sẽ bị schema của PR #81 chặn; cần thử bản `https://`.
- **Link bản án:** BA-HN3-02 và BA-CH-03 đã chọn bản, còn cần mở kiểm.
- **Worktree đã merge, chưa gỡ:** `002-optional-snapshot`, `002-remove-coderabbit`, `009-ocr-decision`.
