---
id: 2026-12-24-01
prev: 2026-12-23-01-official-sources-owner-merge.md
branch: ide/chore-handoff-1224 (worktree .worktrees/chore-handoff-1224)
spec: 001-data-contract, 002-ingestion-v2
commits: b0f48ff..005af6f | PR #81, #82, #83 đã vào main; PR #89, #90 đang mở
author: Claude Code (Opus)
---

# Handoff 2026-12-24-01: link nguồn, hiệu lực và kiểm chéo danh mục lao động

## 1. Mục tiêu phiên
Điền và kiểm link nguồn cho các dòng lao động trong `catalog.csv`, rà tình trạng hiệu lực theo ngày đưa sản phẩm vào dùng,
để chủ dự án tải văn bản (chuẩn bị cho spec 002, B1). Cuối ngày thêm: rà số hiệu, thay bằng văn bản hợp nhất (VBHN) và dựng bộ kiểm chéo.

## 2. Đã làm
**Repo:** chủ dự án đã merge PR #81, #82, #83. Hai PR mới, CI xanh, chờ chủ dự án duyệt:
- **#89**: spec 002 và 004, truy xuất trả cả quy định sắp có hiệu lực kèm nhãn.
- **#90**: bộ kiểm chéo danh mục (`be/intake/check_catalog.py`, test, `docs/kiem-danh-muc.md`).

**GitHub:** đã tạo issue #84–#88 từ 5 đề xuất của handoff trước; đã comment kết quả LD-67, LD-102 vào #84.

**Dữ liệu ngoài repo** (từng thay đổi ghi ở `Data/danh_muc/LOG.md`, mục 2026-12-24)
- `catalog.csv` từ 247 lên 268 dòng: 18 dòng lao động (LD-109 đến LD-124, LD-23b, LD-24b) và 3 dòng dùng chung (CH-72 đến CH-74).
- 110/126 dòng lao động có link nguồn. 14 dòng đã hết hiệu lực toàn bộ, để trống theo ý chủ dự án; LD-23b, LD-24b chưa có trang
  chính thống.
- Rà số hiệu: sửa LD-23, CH-70, DD-15, DD-45; thêm ngày ký vào tên các VBHN đã biết ngày.
- Thay văn bản gốc bằng VBHN ở LD-06 (19/VBHN-VPQH) và LD-19 (90/VBHN-VPQH). LD-11, LD-13 chuyển `bo_qua` vì VBHN đã có ở LD-23, LD-24.
- Thêm LD-23b (212/2026/VBHN-LQ-VPQH) và LD-24b (204/2026/VBHN-LQ-VPQH), dùng cùng LD-23, LD-24.
- Đã thay link ở 32 dòng (30 dòng lao động, DD-18, CH-27); link cũ giữ trong `notes`.
- 32 dòng hết hiệu lực toàn bộ được tìm văn bản thay thế: 27 dòng đã có trong danh mục, 4 dòng được thêm mới
  (LD-121 đến LD-124), LD-107 không tìm thấy.
- Tiêu chí kiểm link: `Data/xu_ly/link/tieu_chi.md`.

## 3. Kiểm tra và số đo
| Việc kiểm | Kết quả | File kết quả |
|---|---|---|
| CI trên `main` sau PR #83 | xanh | — |
| Kiểm link lượt 1 (Sonnet, 74 dòng) | 53 đạt, 3 sai link, 3 nên thay, 15 chưa xác nhận | `Data/xu_ly/link/ra1.json`–`ra5.json` |
| Kiểm link lượt 2 (Sonnet, 37 dòng) | 21 đạt, 11 nên thay, 5 chưa xác nhận | `Data/xu_ly/link/ra6.json`–`ra8.json` |
| Rà hiệu lực 47 dòng `con_hieu_luc` | 13 có dấu hiệu thay đổi, 34 không thấy thay đổi | `Data/xu_ly/hieu_luc/` |
| `python dong_bo.py --xem` (máy và Drive) | 5 file khớp | — |
| Tra mù 30 số hiệu CH (Gemini) | 30 khớp; CH-20 mới có nguồn ngoài | `Data/xu_ly/so_hieu/a1.json` |
| Tìm VBHN mới nhất, 11 văn bản lao động (Gemini) | 9 dòng khớp bản mới nhất; LD-23, LD-24 có bản mới hơn | `Data/xu_ly/so_hieu/b3.json` |
| Tìm VBHN mới nhất, 18 văn bản CH, DD (Gemini) | CH-05, 06, 08, 09, 70 có bản danh mục chưa ghi | `Data/xu_ly/so_hieu/b1.json`, `b2.json` |
| Test bộ kiểm; 10 lỗi cài vào bản sao danh mục | 12 test đạt; bắt được 8 lỗi, 2 lỗi chưa thử được (HN-22, DD-26) | PR #90 |

Chưa chạy, chưa kiểm:
- Link được kiểm qua kết quả tìm kiếm, không mở trang tự động. Chủ dự án mới mở và xác nhận 10 dòng: LD-03, 27, 44, 48,
  106, 119, 121, 122, 123, 124.
- 14 dòng "đạt" ở lượt 2 chỉ khớp theo tên file.
- "Không thấy thay đổi" không có nghĩa là đã xác nhận còn hiệu lực.
- 16 dòng lao động còn trống `status`: LD-02, 06, 11, 13, 15b, 19, 23, 23b, 24, 24b, 25, 28, 30, 31, 45, 110. Chủ dự án tự kiểm.
- Kiểm chéo mới có một lượt Gemini, chỉ đọc kết quả tìm kiếm. 113 số hiệu lao động chưa được tra. 208 số hiệu do Sonnet tra
  không được tính (mục 5).
- Chưa rà 17 dòng lao động `het_hieu_luc_mot_phan` và link của 23 dòng HN, DD, CH.

## 4. Rà soát issue
Lượt viết handoff này không thao tác trên GitHub: chưa gắn label `stale`, chưa xếp lịch hay đóng issue nào. 25 issue đã
chạm mức `Giữ` 3; đề xuất bên dưới chờ chủ dự án quyết.

| ID | Hành động | Ghi chú |
|---|---|---|
| #84 | opened, touched | LD-67, LD-102 đã rõ (comment 24/12); còn LD-39, LD-52 |
| #85 | opened, touched | Thêm LD-110 và LD-121 đến LD-124; đã chọn VBHN cho LD-06, 11, 13, 19, 23, 24; còn thiếu link LD-23b, LD-24b (chưa comment lên issue) |
| #86 | opened | GD-01-2016 chưa có link chính thống |
| #87 | opened | Che PII: tách riêng hay nằm trong luồng tài liệu |
| #88 | opened | Tài khoản GitHub không có quyền admin cho agent |
| #1 | touched | Danh mục đầy đủ hơn; chưa văn bản nào qua B1–B5 |
| #5 | touched | 110/126 dòng lao động có link; 10 dòng đã được người mở kiểm |
| #8 | touched | Đã cập nhật `status` theo mốc 01/01/2027; còn 16 dòng lao động trống |
| #9 | touched | Các dòng còn thiếu đã có link; 42 dòng lao động có link, chờ tải |
| #10, #22 | carried (Giữ 1) | Chờ có file trong `Data/nhap/` |
| #3, #4, #6, #7 | quá hạn (Giữ 3) | Dữ liệu cũ, sẽ thay bằng nhập lại. Đề xuất: `scheduled` → specs/002 T024 |
| #15 | quá hạn (Giữ 3) | Issue cha; đóng khi các issue con đóng |
| #25 | quá hạn (Giữ 3) | Đề xuất: dựng môi trường trước khi viết code spec 002, `scheduled` → specs/002 T001 |
| #35, #68 | quá hạn (Giữ 3) | Đều chờ VM. Đề xuất: `scheduled` → specs/002 T029 |
| #16, #19, #20, #23 | quá hạn (Giữ 3) | Đã quyết 20/12. Đề xuất: chép vào spec 007, 004, 005, 010 rồi đóng |
| #18 | quá hạn (Giữ 3) | Đề xuất: chủ dự án chọn lọc cứng hay lọc mềm |
| #24 | quá hạn (Giữ 3) | Đề xuất: chủ dự án chọn cách xử lý 606 file |
| #32 | quá hạn (Giữ 3) | Đề xuất: đóng `not planned` nếu không còn dùng AI Studio |
| #11 | quá hạn (Giữ 3) | Đề xuất: đưa vào spec 011 khi lập task |
| #14 | quá hạn (Giữ 3) | Issue cha; đóng khi các câu hỏi con đóng |
| #27, #28, #29, #30, #39 | quá hạn (Giữ 3) | Đề xuất: đưa vào task khi lập plan cho spec 003 (#27 thêm spec 004, #39 thêm spec 007) |
| #36, #37, #38 | quá hạn (Giữ 3) | Đề xuất: #37, #38 vào task của spec 007; #36 vào spec 003 |

## 5. Quyết định mới (chủ dự án, 24/12)
- **Mốc hiệu lực:** sản phẩm bắt đầu dùng ngày 01/01/2027. Văn bản có hiệu lực từ ngày đó trở về trước được ghi là có hiệu
  lực; văn bản có hiệu lực sau đó giữ `chua_co_hieu_luc`.
- **Hiệu lực là nhãn, không phải bộ lọc:** văn bản có hiệu lực trong năm 2027 được dùng để trả lời, miễn là nêu rõ quy định nào
  đang áp dụng, quy định nào sắp áp dụng từ ngày nào (#89).
- **Kiểm chéo không dùng Claude**, vì Claude đã làm danh mục. Mọi ô lệch đều phải báo; ô lệch đi thẳng tới người duyệt. Hết hạn mức
  Gemini thì ghi log và chờ lệnh.
- **Làm mảng lao động trước.**
- **Số VBHN:** mẫu có năm (`212/2026/VBHN-LQ-VPQH`) chỉ áp dụng từ 01/07/2026; bản ký trước giữ số cũ, tên phải ghi ngày ký.
- **Chưa đủ căn cứ về hiệu lực** thì để nguyên (LD-21, 52, 63, 105).
- **Link nguồn:** không dùng link tạm hay bài giới thiệu; không có trang văn bản hoặc file gốc khớp số hiệu thì để trống.
- **Trang bên thứ ba** chỉ dùng để dò số hiệu và quan hệ thay thế, không làm `source_url`.
- **Nhiều link cùng đạt:** ưu tiên link có bản tải, rồi đến cơ quan ban hành cấp cao hơn.
- **Phân model:** Sonnet chạy bằng gói Claude; Antigravity chỉ dùng model Gemini.

## 6. Việc tiếp theo
1. Chủ dự án duyệt và merge #89, #90.
2. Khi có lệnh và hạn mức Gemini, tra tiếp 113 số hiệu lao động, P0 và P1 trước — bắt đầu từ: `Data/danh_muc/LOG.md`, mục 24/12, đoạn
   "Kiểm chéo danh mục" (thứ tự thẻ và lệnh chạy).
3. Chủ dự án tải 5–10 file đầu, ví dụ LD-02, LD-111 — bắt đầu từ: lọc `download_status = da_tim_link` trong
   `catalog.csv`; lưu vào `Data/nhap/quy_pham/`, tên file là `{id}`, xong đổi thành `da_tai`.
4. Chủ dự án đọc và duyệt spec 001, 002 (spec 002 đọc sau khi merge #89) — bắt đầu từ: `specs/001-data-contract/spec.md`.

## 7. Phiên sau cần biết
- **Phải đổi `status` theo ngày, chưa có gì tự nhắc:**

  | Ngày | Dòng | Đổi thành |
  |---|---|---|
  | 05/01/2027 | LD-112 | `con_hieu_luc` |
  | 01/02/2027 | LD-120 | `con_hieu_luc` |
  | 01/02/2027 | LD-67 | `het_hieu_luc_toan_bo`; khoản 2 Điều 43 của LD-07 cũng hết hiệu lực |
  | 01/03/2027 | LD-48, 109, 118, 119, HN-43, CH-71, DD-15 | `con_hieu_luc` |
  | 01/07/2027 | DD-45 | `con_hieu_luc` |

- **Trùng số hiệu:** Quốc hội đánh số luật và nghị quyết riêng, nên 52/2026/QH16 và 54/2026/QH16 đều vừa là luật vừa là nghị
  quyết. Số VBHN cũng lặp lại giữa các năm. Phải khớp cả loại văn bản và ngày.
- **File cũ có thể lẫn văn bản khác:** LD-01, 09, 10, 17, 50, 51, 53, 54, 71, 74 từng dùng link cả số Công báo; kiểm file trước
  khi xử lý.
- **Vì sao giữ hai VBHN của cùng một luật:** bản mới đã thay chữ ở các điều sửa đổi có hiệu lực từ 01/03/2027; nguyên văn đang áp dụng chỉ
  còn ở bản trước.
- **Dòng gốc đòi VBHN:** nhiều dòng CH, DD, HN và LD-01 có tên ghi "VBHN" nhưng số hiệu là văn bản gốc. Bộ kiểm (#90) liệt kê đủ.
- **Số đang ghi đã cũ, chưa sửa:** CH-70 (có 185/2026/VBHN-LQ-VPQH), HN-22 (có 410/VBHN-BTP), DD-26 (có 52/VBHN-BNNMT).
- **Hạn mức Gemini:** hai thẻ tra đầu tiên tốn 17% hạn mức tuần; lúc dừng còn 19% tuần, 5% của khung 5 giờ.
- **`catalog.csv`:** mở bằng Excel thì agent không ghi được; lưu lại dạng CSV UTF-8. Thứ tự dòng đã đổi do sắp xếp trong Excel.
- **Worktree đã merge, chưa gỡ:** `002-optional-snapshot`, `002-remove-coderabbit`, `009-ocr-decision`,
  `fix-intake-provenance`, `chore-owner-merge`, `chore-handoff-1223`; `chore-ld-links` không có commit nào.
