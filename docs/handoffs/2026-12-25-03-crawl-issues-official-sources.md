---
id: 2026-12-25-03
prev: 2026-12-24-03-parser-trial-prep.md
phien: crawl
branch: ide/chore-handoff-1225 (worktree .worktrees/chore-handoff-1225)
spec: 001-data-contract, 002-ingestion-v2, 008-validity-web-check
commits: PR #99, PR #100 (đã merge) và commit chứa handoff này
author: Claude Code (Opus)
---

# Handoff 2026-12-25-03: rà issue dữ liệu, nguồn chính thống dùng chung, chia STATE theo phiên

Số 01 và 02 của ngày này thuộc phiên `parser`, trên nhánh `ide/fix-spec-parser-ld` (chưa mở PR).

## 1. Mục tiêu phiên
Tổng kết các issue về dữ liệu và xử lý, rồi làm lần lượt theo hướng chủ dự án chọn; sửa `STATE.md` để các phiên không nhận nhầm việc của nhau.

## 2. Đã làm
- `STATE.md` chia khối theo phiên, kèm skill và mẫu handoff (PR #100).
- Danh sách nguồn chính thống dùng chung `be/config/legal_sources.json`; siết nhãn `dung`; `resolve_links.py` đổi link chuyển hướng của Gemini
  ra địa chỉ thật (PR #99).
- Danh mục lao động thêm LD-30b, LD-73b (#85), đã tải, chủ dự án đã kiểm. `catalog.csv` có 273 dòng, `nhap/quy_pham/LD/` có 43 file của 41 văn bản.
- GD-01-2016 giữ link ngoài (#86), GD-01-2018 giữ link `http`: hai ngoại lệ có cờ "KIỂM LINK".
- Đóng 10 issue, mở 2 (mục 4).

## 3. Kiểm tra và số đo
| Việc kiểm | Kết quả | File kết quả |
|---|---|---|
| Test offline trên nhánh PR #99, chia 4 phần | 180 test, qua, bỏ qua 5 | — |
| CI của PR #99, #100 | Xanh | — |
| Bộ kiểm chéo theo quy tắc mới, dòng lao động | 131 dòng: 112 đạt số hiệu, 3 chuyển sang `chua_xac_minh` (LD-11, 38, 83), 16 chưa có lượt tra | — |
| Giải link chuyển hướng | Còn 4 link chưa giải được (LD-11, LD-25, LD-30, CH-05) | `Data/xu_ly/so_hieu/LD_gop.json`, `Data/xu_ly/kiem_cheo/kc_CH1.json` |
| Dạng file đã tải (43 file lao động, HN-44, AL-04-2016) | 45 file: 17 có chữ, 21 scan, 2 scan kèm lớp chữ, 1 lẫn, 4 `.doc` | `Data/xu_ly/kiem_dang_file.csv` |

Chưa chạy: lượt Gemini cho 156 dòng CH, án lệ, bản án, giải đáp (hết hạn mức tuần).

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #3, #4, #6, #7 | accepted | Dữ liệu đợt cũ, sẽ nhập lại từ đầu; điều kiện còn cần đã chép sang #1. Chủ dự án quyết |
| #8, #85, #94 | closed | #8: spec 002 FR-026; #85: LD-30b, LD-73b; #94: PR #99 |
| #18, #30 | closed | Gộp vào #98 |
| #86 | accepted | Không có bản ở nguồn chính thống, giữ ngoại lệ |
| #97, #98 | opened | Xử lý thời gian trong câu hỏi; sửa spec truy xuất (lọc mềm, đo hybrid) |
| #1 | touched | Nhận điều kiện từ #3, #4, #6, #7; chưa văn bản nào qua đủ B1–B5 |
| #92 | touched | Có cấu hình và module; giữ mở tới khi B4, B5 dùng |
| #93 | touched | Đã ghi quyết định vào issue, chờ sửa spec cùng #97 |
| #5, #9, #10 | carried | Chờ B1; #9 đóng khi 6 văn bản thiếu được nhập |
| #22, #84, #96 | carried | Chủ dự án giữ mở: đang thử spec và code ở phiên `parser` |
| #28, #35, #68, #87, #95 | carried | Chủ dự án giữ nguyên |
| #101 | carried | Do phiên `kiem-pr` mở khi review PR #99; chưa làm |
| #102, #103 | carried | Do phiên `kiem-pr` mở khi review PR #100; chờ chủ dự án chọn phương án |
| #11, #14, #15, #16, #19, #20, #23, #24, #25, #27, #29, #32, #36, #37, #38, #39, #88 | carried | Ngoài phạm vi phiên `crawl`, không đụng tới |

## 5. Quyết định mới (chủ dự án, 25/12)
- Dòng P0, P1: mỗi lượt tra phải có nguồn chính thống riêng; hai lượt khác họ model, Claude không được là lượt duy nhất.
- Chỉ nhận link `https`. Link `http` của cổng nhà nước là ngoại lệ, duyệt từng dòng, có cờ "KIỂM LINK" (spec 001 FR-003).
- Lọc lĩnh vực mềm, không loại văn bản (#98). `sap_hieu_luc` chỉ dùng khi hỏi về hiện tại hoặc tương lai, cửa sổ 12 tháng (#93).
- Cần quy trình xử lý mốc thời gian trong câu hỏi: bàn ở #97 trước khi sửa spec.

## 6. Việc tiếp theo
1. Chủ dự án quyết 42 mục xung đột — bắt đầu từ: `Data/xu_ly/danh_sach_xung_dot.html`; quyết xong mới ghi vào danh mục.
2. Chủ dự án tải tay LD-02, 27, 33, 36, 38, 44, 118 và GD-01-2018 — đặt tên theo mã, vào `Data/nhap/`.
3. Lượt Gemini cho 156 dòng, sau 28/12 khoảng 16:54 và khi có lệnh — bắt đầu từ: 7 thẻ `kc_*` ở `.handoff/so-hieu/cards/` (checkout chính), chỉ
   Hydrogen hoặc Helium. Tra xong chạy ngay `python -m intake.resolve_links <file>`, rồi so với lượt Sonnet trong `Data/xu_ly/kiem_cheo/`.
4. #101: tách `check_catalog.py` (310 dòng, quá giới hạn 300) và ghi file qua file tạm. Nên làm trước việc 3, vì `resolve_links.py` đang ghi đè trực tiếp
   file kết quả tra.

## 7. Phiên sau cần biết
- 39 dòng lao động P0, P1 đạt nhờ hai lượt đều là Gemini, chưa đủ hai họ model. Bộ kiểm không tự phát hiện được. Kết quả tra cũ của Claude nằm ở
  `Data/xu_ly/so_hieu/claude_khong_tinh/`, có thể dùng làm lượt thứ hai nếu chủ dự án đồng ý.
- Số và ngày của LD-73b chỉ có trong lớp chữ ký số của PDF, trích chữ thường không ra.
- Trên Drive còn `catalog.gsheet` từ 22/12, không được đồng bộ, dễ xem nhầm với `catalog.csv`.
- `ide/fix-spec-parser-ld` sẽ xung đột với `main` ở `STATE.md` (giữ bố cục mới, lấy khối `parser` của nhánh đó) và dòng T018 trong
  `specs/002-ingestion-v2/tasks.md` (giữ cả hai phần thêm).
- Excel đang mở `catalog.csv` thì file bị khóa: kiểm khóa trước khi ghi.
- Đổi `status` theo ngày: gần nhất là 05/01/2027 (LD-112), 01/02/2027 (LD-120 còn, LD-67 hết), 01/03/2027 (LD-48, 109, 118, 119, 23b, 24b, 125).
- Năm worktree của các PR đã merge có thể gỡ: `chore-handoff-1224`, `chore-kiem-danh-muc`, `fix-hieu-luc-sap-toi`, `fix-nguon-kiem-cheo`,
  `chore-state-phien`. Kiểm file chưa commit trước khi gỡ.
