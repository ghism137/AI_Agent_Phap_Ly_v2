---
id: 2026-12-25-01
prev: 2026-12-24-02-status-rules-crawl-prep.md
branch: ide/fix-spec-parser-ld (worktree .worktrees/fix-spec-parser-ld)
spec: 001-data-contract, 002-ingestion-v2
commits: 508be9d..commit chứa handoff này; phần code từ e6ad236. Chưa mở PR
author: Claude Code (Opus, Sonnet)
---

# Handoff 2026-12-25-01: parser v2 và cách chia chunk cho văn bản lao động

## 1. Mục tiêu phiên
Viết và chạy thử bộ đọc file, bộ tách cấu trúc và bộ chia chunk (spec 002: T001, T004, T006, T009, T010, T012, T013, T033, T058, T059) trên
một số văn bản lao động; chọn cách chia chunk. Chủ dự án cho viết code khi spec còn Draft, chỉ trên nhánh này.

## 2. Đã làm
- Bộ đọc docx và PDF có lớp chữ; bộ tách Điều, Khoản, điểm, phụ lục, phần trích trong văn bản sửa đổi (`be/intake/`).
- Bộ chia chunk (`be/ingestion/v2_chunker.py`, `v2_split.py`, `v2_blocks.py`) với ba cách A, B, C và ngưỡng là tham số.
- PDF: tách chú thích chân trang của văn bản hợp nhất, đặt lại hộp chữ (`85d8237`). docx: nhận khối chữ ký dạng bảng (`ec12f42`).
- So A, B, C ở bốn ngưỡng bằng BGE-M3 thật, tìm kiếm trong bộ nhớ, không ghi Qdrant.
- Spec 001, 002 sửa theo các quyết định ở mục 5: `510d8f8`, `891eb41`, `291a652`. Code theo spec mới: `73f804a`.

## 3. Kiểm tra và số đo
| Việc kiểm | Kết quả | File kết quả |
|---|---|---|
| `python -B -m unittest discover -s tests` (trong `be/`, cài như CI) | 293 test, OK, bỏ qua 2 | — |
| 17 ca hồi quy của parser v1 thuộc cấu trúc, chunk, làm sạch | Qua hết | — |
| 8 văn bản thật, ba cách chia, bốn ngưỡng | Đạt mọi điều kiện: đúng schema, nguyên văn, không mất hay trùng chữ, chạy lại ra như cũ | `Data/xu_ly/thu_nghiem/NHAT_KY.md` |
| Locator so với đáp án đã duyệt | LD-111, 111_pl01, 31, 43, 15b khớp hết; LD-119 thiếu 1 trong 111 vì nằm trên trang ảnh, có cảnh báo | như trên |
| Locator LD-06, LD-24b | Khớp một cách đọc độc lập bằng code; chưa có đáp án do người duyệt | `Data/xu_ly/thu_nghiem/dot2/DUYET/` |
| So cách chia, ngưỡng 2000, 51 câu, top-5 đủ bằng chứng (dense) | A 43, B 43, C 46 | `Data/xu_ly/thu_nghiem/BAO_CAO_BUOC3.md` |

Hai test bỏ qua: một thiếu dữ liệu v1 trên máy, một chờ hàm `effective_date` chưa viết.

Chưa chạy: SC-007 trên cả kho; văn bản scan và `.doc` ngoài đợt thử; CI trên GitHub chỉ chạy khi mở PR.

## 4. Rà soát issue
Phiên này không thao tác trên GitHub. "Quá hạn" là đã giữ từ 3 lần; đề xuất cho từng dòng ở handoff 2026-12-24-01 mục 4, đang chờ chủ dự án.

| ID | Hành động | Ghi chú |
|---|---|---|
| #1 | touched | Có bộ đọc, tách và chia chunk chạy được; chưa văn bản nào qua đủ B1–B5 |
| #10 | touched | Bộ sinh `doc_id`, `locator` (T006) xong, chờ duyệt |
| #22 | touched | PDF có trang ảnh lẫn trong thân được phát hiện và cảnh báo; OCR chưa làm |
| #5, #8, #9 | carried (Giữ 1) | Phiên này không làm phần danh mục |
| #84 đến #88 | carried (Giữ 1) | Không đụng tới |
| #92, #93, #94 | carried (Giữ 1) | Mở ngày 24/12, chờ chủ dự án quyết |
| #3, #4, #6, #7, #11, #14, #15, #16, #18, #19, #20, #23, #24, #25, #27, #28, #29, #30, #32, #35, #36, #37, #38, #39, #68 | quá hạn | Chờ chủ dự án duyệt đề xuất |

Vấn đề mới, **chưa tạo issue** vì cần chủ dự án cho phép thao tác trên GitHub:
1. (P1, code, spec 002 và 004) Tìm kiếm lẫn văn bản cùng chủ đề: thông tư, nghị định về tai nạn lao động đứng trước luật. Chỉ tìm trong đúng văn bản
   thì 49/51 câu đủ bằng chứng, tìm cả kho thử thì 46/51 (cách C, ngưỡng 2000, dense).
2. (P1, data, spec 002) Bảng trong PDF ra chữ thô, mất cột. Code mới ghi cảnh báo `pdf_table_raw`; B4 chưa đưa vào hàng đợi duyệt.

## 5. Quyết định mới (chủ dự án, 25/12)
- Cách chia chunk mặc định là C, chia theo cấu trúc, mỗi Khoản một chunk, ngưỡng 2000. Chia theo ngữ nghĩa chỉ còn dùng cho Nhận định của án
  lệ. Lý do: ranh giới sạch hơn, chunk ngắn hơn, không cần model khi chia. Phần hơn về tìm kiếm nhỏ, chưa đủ kết luận bằng thống kê.
- Được tách chú thích chân trang và đặt lại hộp chữ khi đọc PDF (research R5). PDF có bảng phải cảnh báo cho người duyệt.
- Phụ lục dài cắt theo đề mục rồi mục đánh số; Khoản sửa đổi dài cắt trong phần trích; phần mở đầu không thành chunk; Khoản `1đ` là `k1dd`, Điều
  `12đ` là `12dd`.
- LD-43 là `het_hieu_luc_toan_bo` từ 01/10/2026 (`Data/danh_muc/LOG.md`).

## 6. Việc tiếp theo
1. Chủ dự án duyệt dàn ý LD-06, LD-24b và câu hỏi Q37 đến Q52 — bắt đầu từ: `Data/xu_ly/thu_nghiem/dot2/DUYET/` và `dot2/cau_hoi/`. Sửa câu nào
   thì chấm lại bằng `buoc3/cham.py`, không phải embed lại chunk.
2. Chủ dự án quyết mở PR cho nhánh này và duyệt spec 001, 002.
3. Làm nốt T012 và T033 — bắt đầu từ: CLI theo `specs/002-ingestion-v2/contracts/cli.md`, đọc manifest, chặn chunk lỗi schema, ba ngưỡng từ biến môi trường.

## 7. Phiên sau cần biết
- 16 câu Q37 đến Q52 do agent soạn, tạo ra gần hết phần C hơn A và B. Nếu sửa nhiều câu thì phải xem lại kết luận ở research R20.
- pypdf dưới 7.2 chèn dấu cách vào giữa từ; `read_pdf` từ chối bản cũ.
- Không đưa văn bản thật, đáp án hay câu trích vào repo. Bộ thử, đáp án và script đo nằm ở `Data/xu_ly/thu_nghiem/`; cách chạy ở `NHAT_KY.md`.
- Chủ dự án giữ một số văn bản LD để chấm cuối: chỉ mở các mã đã dùng (LD-06, 15b, 24b, 31, 43, 111, 117, 119), cần thêm thì hỏi.
- BGE-M3 trên CPU đạt khoảng 250 đến 550 ký tự/giây; bản nén int8 lệch vector nên không dùng để đo.
