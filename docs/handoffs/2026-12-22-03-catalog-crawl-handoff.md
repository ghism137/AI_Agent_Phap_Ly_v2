---
id: 2026-12-22-03
prev: 2026-12-22-02-t045-catalog-review.md
branch: main (chưa commit; commit qua nhánh ide/* khi chủ dự án cho phép)
spec: 002-ingestion-v2
commits: chưa có (chỉ handoff, STATE.md, tasks.md)
author: Claude Code (Opus) điều phối; Claude Pro Haiku và Sonnet, Antigravity Gemini Hydrogen kiểm P0
---

# Handoff 2026-12-22-03: duyệt T045, catalog đầy đủ, chuẩn crawl gửi người tải

## 1. Mục tiêu phiên
Áp kết quả bảng duyệt T045 vào `catalog.csv` và chuẩn crawl (file 4), làm cho file 4 và catalog đủ để gửi người tải
bên ngoài qua Drive (spec 002, T045).

## 2. Đã làm
Dữ liệu và tài liệu đều ngoài repo; nhật ký từng thay đổi ở `Data/danh_muc/LOG.md`.

- **Kiểm P0 hai nguồn:** Gemini Hydrogen (agy) và Haiku (Claude Pro) tra 24 dòng P0; Gemini chỉ trả link chuyển hướng
  nên Sonnet (Claude Pro) phân xử cả 24 dòng. Kết quả và cột "Link xác minh" ghi vào bảng duyệt
  (`Data/danh_muc/de_xuat/bang_duyet_T045.xlsx`, sheet "Kiểm P0"; CSV `kiem_P0_*.csv`).
- **Chủ dự án duyệt** 9 dòng "Chưa xác minh" và đưa toàn bộ bảng duyệt vào catalog.
- **`catalog.csv` 56 → 267 dòng**, thêm hai cột:
  - `viec_can_lam`: dòng nào cần tải, dòng nào đã có file chỉ thiếu link, dòng nào bỏ qua.
  - `status`: tình trạng hiệu lực (4 giá trị như spec 001), điền sẵn 83 dòng.
  - Gồm 146 văn bản mới từ T045, 30 văn bản dùng được và 26 văn bản hết hiệu lực có sẵn trong kho lao động cũ, HN-44.
  - Cần tải 186 dòng (P0 35, P1 93, P2 54, P3 4); 72 dòng chỉ điền `source_url`; 7 đủ; 2 bỏ qua (trùng).
- **Chuẩn crawl (file 4) 1.1 → 1.6:**
  - Mục 3 viết lại theo cây `Data/` thật, hướng dẫn người tải 8 bước, quy tắc một dòng nhiều văn bản.
  - Mục 4 giải thích hai cột mới; mục 5, 7, 8 theo các quyết định.
  - Mục 11: tra web 12 điểm cần xác minh, ghi kết quả và hướng xử lý; áp vào catalog (LD-15b, CH-07b, CH-07c, DD-14b).
  - Mục 12: việc cần tải theo `viec_can_lam`.
- **Drive dùng chung** (thư mục `ĐALN_Phap_Ly/Agent_pháp_lý_v2`): chép file 4 bản 1.6, `catalog.csv`, `LOG.md`; sửa
  file 2 (trả lời 6 câu hỏi cho team data) và file 3 (D5, D6 theo catalog; chốt án lệ và văn bản hết hiệu lực) trên
  Google Docs.
- **HN-44:** file NĐ 82/2020 khôi phục từ lịch sử git (`DATA/Dan_Su/nghi_dinh/`, commit `1726187`) vào `Data/nhap/HN-44/`.
- Gỡ worktree `agy-t045`, `agy-t045-ch2` (sạch, 0 commit trước main); xóa bản sao lưu xlsx, chỉ giữ một bảng duyệt.
- Điền nội dung `Docs_Đồ Án/01. Project_Proposal.docx` (ngoài repo, 3 trang, để trống tên sinh viên và thời gian).
- `tasks.md`: T045 → `[X]`.

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| Đếm `catalog.csv` (`csv.DictReader`, utf-8-sig) theo `domain` × `viec_can_lam` | 267 dòng; bảng số ở LOG | `Data/danh_muc/LOG.md` |
| `validate.py` (skill docx) + Word xuất PDF cho file 4 | PASSED; 25 trang | — |
| Đối chiếu md5 file 4, catalog giữa máy và Drive | trùng | — |

Không chạy được / chưa chạy: kiểm mẫu bằng tay các giá trị `status` điền sẵn từ lần rà kho T044 (chưa đối chiếu nguồn
bậc 1); kết quả tra mục 11 phần lớn từ trang tổng hợp, chưa mở trang vbpl.vn.

## 4. Rà soát issue
Cùng ngày với handoff trước nên `Giữ` không tăng. Không có thao tác GitHub trong phiên (chưa được phép); các dòng
`touched` cần comment khi được phép.

| ID | Hành động | Ghi chú |
|---|---|---|
| #1 | touched | Catalog đầy đủ 267 dòng, có `status` và `viec_can_lam`; T045 xong, T044 còn bước chuyển file |
| #9 | touched | 6 văn bản thiếu đều có dòng catalog và file (LD-04, 08, 18, 19, 20, 21); đóng khi đã nhập lại |
| #8 | touched | Quyết định: văn bản hết hiệu lực đã có file thì giữ, ghi `status`; 28 dòng `het_hieu_luc_toan_bo` |
| #5 | touched | 72 dòng có file nhưng thiếu `source_url`, giao người tải điền (file 4 mục 12) |
| #21 | touched | Kiểm P0 hai nguồn + Sonnet; tra mục 11; link Gemini là chuyển hướng, không dùng làm bằng chứng |
| #10 | carried (Giữ 2) | Cấu trúc lại `Data/` (chuyển file `dung` sang `nhap/{id}/`) chờ chủ dự án duyệt |
| #3, #4, #6, #7 | carried (Giữ 2) | Dữ liệu release cũ; xử lý khi nhập lại B1–B5 |
| #11, #14, #15, #16, #18, #19, #20, #22, #23, #24, #25, #27, #28, #29, #30, #32, #35, #36, #37, #38, #39 | carried (Giữ 2) | Chưa đụng trong phiên |
| #68 | carried (Giữ 0) | Chưa đụng |

## 5. Quyết định mới
- Duyệt 9 dòng "Chưa xác minh" theo đề xuất; đưa toàn bộ bảng duyệt T045 vào catalog (chủ dự án).
- Cho phép tải án lệ (chủ dự án); bản án, công văn vẫn chưa crawl.
- Văn bản hết hiệu lực: đã có file thì giữ, ghi `status` (và `valid_to`) trong metadata; chưa có thì không tải (chủ dự án).
- Bàn giao cho người tải qua Drive, không đẩy dữ liệu lên GitHub (chủ dự án, khớp #17).
- Thêm cột `viec_can_lam`, `status` vào `catalog.csv` (không có schema khóa cột catalog).

## 6. Việc tiếp theo
1. Chủ dự án duyệt kế hoạch cấu trúc lại `Data/` (chuyển file `dung` sang `nhap/{id}/`, xử lý `Data_Raw_n_Processing/`)
   — bắt đầu từ: `Data/Data_Raw_n_Processing/danh_gia_raw.csv`, T044.
2. Gửi file 4 bản 1.6 + `catalog.csv` cho người tải, chia theo lĩnh vực, P0 trước; nhận lại qua Drive rồi ghép catalog
   theo `id` — bắt đầu từ: file 4 mục 3, 12.
3. Nhập lại B1–B5 cho dòng P0 đã có file và trang nguồn — bắt đầu từ: `specs/002-ingestion-v2/quickstart.md`.

## 7. Phiên sau cần biết
- Sau mỗi lần sửa `catalog.csv` phải chép lại lên Drive và ghi `Data/danh_muc/LOG.md`. Không mở catalog bằng Google
  Sheets; Excel phải lưu "CSV UTF-8".
- Bản file 2, 3 trong `Doc_for_v2/` là bản xuất 20/12, cũ hơn Google Docs trên Drive; Drive là bản chính.
- Giá trị `status` điền sẵn từ T044 chưa đối chiếu nguồn bậc 1; 133 dòng còn `verify = co`.
- File 4 trang 6 có một đoạn chủ dự án tự thêm ("Khả năng là luật lao động được crawl chưa chắc ..."), giữ nguyên.
