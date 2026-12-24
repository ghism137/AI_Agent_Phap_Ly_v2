---
id: 2026-12-24-02
prev: 2026-12-24-01-ld-source-links.md
branch: ide/chore-handoff-1224 (worktree .worktrees/chore-handoff-1224)
spec: 001-data-contract, 002-ingestion-v2
commits: c120ada, 880d3e6 (PR #89); bc50024 (PR #90); handoff này ở PR #91
author: Claude Code (Opus)
---

# Handoff 2026-12-24-02: quy tắc hiệu lực, số hiệu lao động, chuẩn bị tải

## 1. Mục tiêu phiên
Kiểm xong số hiệu mảng lao động, ghi quy tắc xác định hiệu lực vào spec 001, 002, cập nhật chuẩn crawl (file 4) để mọi mảng tải theo
cùng một cách.

## 2. Đã làm
**Trong repo** (đã push, CI xanh ở #89 và #90, chờ chủ dự án merge):
- Worktree `fix-hieu-luc-sap-toi` (PR #89), spec 001 và 002: giá trị `chua_xac_dinh`; `chua_xac_dinh` và `het_hieu_luc_mot_phan` ngang
  `con_hieu_luc`; máy kết luận hiệu lực, khác danh mục thì thay và gắn cờ `status_conflict` (001 FR-029; 002 FR-026, FR-027, R19, T057); dòng `bo_qua` không được xử lý hay chia chunk (002 FR-028);
  thư mục con theo mảng (002 FR-012); câu trả lời trích văn bản `chua_xac_dinh` kèm câu cảnh báo (004 FR-010).
- Worktree `chore-kiem-danh-muc` (PR #90): bộ kiểm nhận `chua_xac_dinh`; `file_kind.py` tìm cả file trong thư mục con của
  `nhap/quy_pham/`; luật kiểm danh mục rút từ lỗi đã gặp (`.Agent/rules/catalog-check.md`).
- Handoff này và `STATE.md` (PR #91).

**Ngoài repo** (chi tiết ở `Data/danh_muc/LOG.md`, mục 24/12):
- `catalog.csv` có 271 dòng: thêm LD-125, 126, 127; sửa số CH-70, HN-22, DD-26; sửa tên và ngày ký một số dòng LD.
- Chủ dự án điền link 17 dòng LD; đã ghi `status` 19 dòng LD và 56 dòng CH. Mảng LD đủ link và `status`.
- File 4 lên bản 2.5 trên Drive (2.5: trang không chặn máy thì máy được tải thẳng).
- `nhap/quy_pham/` chia `LD/`, `HN/`, `DD/`, `CH/`.
- Tải 39 trong 46 dòng LD (41 file) vào `nhap/quy_pham/LD/`, chuyển `da_tai`. Còn 7 dòng tải tay: LD-02, 27, 33, 36, 38, 44, 118.
- **Đang làm, chưa xong:** kiểm chéo CH, AL, BA, GD. Sonnet đã tra đủ các dòng; Gemini mới tra 12 dòng CH, còn 156 dòng. Danh sách 42 mục
  chờ chủ dự án quyết: `Data/xu_ly/danh_sach_xung_dot.html`. Danh mục chưa sửa theo kết quả này.
- `Data/xu_ly/danh_sach_tai.html` (lập trước khi tải mảng LD): danh sách tải có link cho LD 46, AL 64, GD 15, BA 24 văn bản.

## 3. Kiểm tra và số đo
| Việc kiểm | Kết quả | File kết quả |
|---|---|---|
| Số hiệu 129 dòng LD | Không thấy số nào sai. 126 dòng tra bằng Gemini; LD-70, 85, 96 do Sonnet mở trang kiểm | `Data/xu_ly/kiem_duyet/LD.csv` |
| Đối chiếu file của 83 dòng `da_tai` | Dòng nào cũng có file chứa đúng số hiệu | `LOG.md` |
| `tests.test_check_catalog`, `tests.test_intake_file_kind` (PR #90) | 18 test đạt | — |
| JSON Schema spec 001, 002 đã sửa | Đọc được; schema 001 hợp lệ, ca thử `provenance.status` đúng | — |
| 41 file LD vừa tải | Đúng số hiệu: máy đọc chữ, bản scan xem ảnh trang có số. 13 có chữ, 4 `.doc`, 1 lẫn một trang ảnh, 23 scan phải OCR | `Data/xu_ly/kiem_dang_file.csv` |
| `dong_bo.py --xem` | 5 file khớp | — |

Chưa chạy, chưa kiểm:
- Đa số dòng LD ưu tiên P2, P3 mới có một lượt tra số hiệu.
- Số hiệu HN, DD chưa kiểm. CH, AL, BA, GD mới có một lượt tra (trừ 12 dòng CH), coi là chưa kiểm chéo.
- Code kết luận hiệu lực (T057) chưa viết.

## 4. Rà soát issue
Phiên này không thao tác trên GitHub. Các issue khác giữ như handoff 2026-12-24-01 mục 4.

| ID | Hành động | Ghi chú |
|---|---|---|
| #1 | touched | Chưa văn bản nào qua B1–B5 |
| #5, #9 | touched | 46 dòng lao động cần tải: đã tải 39, còn 7 |
| #8 | touched | Có quy tắc máy kết luận hiệu lực (spec 002 FR-026) |
| #10, #22 | touched | Đã có 41 file lao động trong `nhap/`, chưa qua B1 |
| #85 | touched | Chủ dự án đã điền link LD-23b, LD-24b, LD-125 (chưa comment lên issue) |

## 5. Quyết định mới (chủ dự án, 24/12)
- Chưa xác định được hiệu lực thì ghi `chua_xac_dinh`. Giá trị này và `het_hieu_luc_mot_phan` được truy xuất, xử lý ngang `con_hieu_luc`.
- Máy đọc văn bản để kết luận hiệu lực. Khác danh mục thì lấy kết luận của máy và báo lại.
- LD-45 là `het_hieu_luc_mot_phan`.
- Dòng `da_tai` không đối chứng được file trong `Data/` thì chuyển về "Tải".
- HN, DD do người khác phụ trách; tải theo file 4.
- LD-32 bỏ qua. Dòng `bo_qua` không vào khâu xử lý dữ liệu.
- Câu trả lời trích văn bản `chua_xac_dinh` phải kèm câu chưa xác nhận hiệu lực.
- Mọi sửa đổi spec phải nằm trong commit riêng (`branching.md` mục 4).
- Kiểm chéo CH, án lệ, bản án, giải đáp bằng cặp Sonnet và Gemini Carbon, Opus duyệt; chỗ xung đột lập danh sách cho chủ dự án. Sau đó chủ dự án
  không cho dùng tiếp Carbon, chuyển sang Hydrogen hoặc Helium.
- Trang nguồn nào không chặn máy thì agent được tải thẳng về `Data/nhap/`. Trang chặn thì người tải bằng trình duyệt.

## 6. Việc tiếp theo
1. Chủ dự án merge PR #89, #90, #91.
2. Chủ dự án tải tay 7 dòng LD còn lại — bắt đầu từ: `Data/danh_muc/LOG.md`, mục cuối; xong chạy `python -m intake.file_kind` trong `be/`.
3. Người phụ trách HN, DD kiểm danh mục mảng mình trước khi tải — bắt đầu từ: file 4, mục 4, "Kiểm danh mục trước khi tải".
4. Làm nốt kiểm chéo CH, AL, BA, GD — bắt đầu từ: 7 thẻ `kc_CH1b`, `kc_CH2`, `kc_CH3`, `kc_BA`, `kc_GD`, `kc_AL1`, `kc_AL2` ở
   `.handoff/so-hieu/cards/` (checkout chính), chạy bằng Hydrogen hoặc Helium. Hạn mức tuần còn 7%, dưới mức dự trữ 10% của
   `dispatch.py`; làm mới 28/12 khoảng 16:54. Chủ dự án duyệt `danh_sach_xung_dot.html` không cần chờ lượt này.
5. Viết T057 sau khi spec 002 được duyệt.

## 7. Phiên sau cần biết
- `status` của HN, DD còn trống: người phụ trách mảng tự ghi, không ghi hộ.
- Đổi `status` theo ngày: bảng ở handoff 2026-12-24-01 mục 7, thêm LD-23b, 24b, 125 (`con_hieu_luc` từ 01/03/2027).
- `docs/kiem-danh-muc.md` mà file 4 nhắc tới chỉ có trên `main` sau khi merge PR #90.
