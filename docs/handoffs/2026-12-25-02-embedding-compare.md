---
id: 2026-12-25-02
prev: 2026-12-25-01-parser-chunk-trial.md
phien: parser
branch: ide/fix-spec-parser-ld (worktree .worktrees/fix-spec-parser-ld)
spec: 001-data-contract, 002-ingestion-v2
commits: a733614..commit chứa handoff này. Chưa mở PR
author: Claude Code (Opus)
---

# Handoff 2026-12-25-02: thử câu hỏi ngắn và so hai model embedding

## 1. Mục tiêu phiên
Kiểm lại cách chia chunk C bằng câu hỏi ngắn, thiếu thông tin; xem BGE-M3 có phải model hợp nhất với C không (spec 002, T059).

## 2. Đã làm
- Đo thêm 16 câu hỏi ngắn, ghi vào research R20 (`a733614`, `a179a42`).
- So BGE-M3 với `AITeamVN/Vietnamese_Embedding` (v1) trên cùng chunk A và C, cùng câu hỏi, ghi vào R20 (`4ae96a7`).
- Tạo issue #95, #96, đưa vào Project #5 mức P1.
- Không sửa code, không đổi FR-006, SC-007 hay model mặc định.

## 3. Kiểm tra và số đo
Số câu đủ bằng chứng trong top-5, tìm bằng dense, ngưỡng 2000. Trong ngoặc: đủ ngay ở chunk đầu.

| Bộ câu | A, BGE-M3 | A, Vietnamese | C, BGE-M3 | C, Vietnamese |
|---|---|---|---|---|
| 51 câu đủ ý | 43 (27) | 50 (40) | 46 (32) | 50 (41) |
| 16 câu ngắn | 11 (5) | 12 (9) | 11 (6) | 13 (10) |

| Việc kiểm | Kết quả | File kết quả |
|---|---|---|
| `python -B -m unittest discover -s tests` (trong `be/`, cài như CI) | 293 test, OK, bỏ qua 2 | — |
| Cách nạp model | Với BGE-M3 ra đúng vector cũ; với Vietnamese_Embedding ra đúng ví dụ trên trang model; sha256 tệp khớp | `Data/xu_ly/thu_nghiem/buoc3/viet.py` |
| Lượng chữ phải đọc, Vietnamese_Embedding, 67 lượt hỏi | C ít hơn A ở 29 lượt, nhiều hơn ở 1, bằng ở 37 | `buoc3/hop_c.txt` |
| Câu trượt có do chỗ cắt không, cách C | 49/51 câu có bằng chứng nằm trọn trong một chunk | `NHAT_KY.md` |

Số đầy đủ, gồm cả dense + sparse: `Data/xu_ly/thu_nghiem/BAO_CAO_BUOC3.md` mục 4b, 4c, 4d.

Chưa chạy: SC-007 trên cả kho; reranker; Vietnamese_Embedding với cách B và các ngưỡng 1000, 1500, 3000.

## 4. Rà soát issue
Cùng ngày với handoff trước nên số lần giữ không tăng. Phiên khác đã đóng #3, #4, #6, #7, #8, #18, #30, #85, #86 trong ngày.

| ID | Hành động | Ghi chú |
|---|---|---|
| #95, #96 | opened | Tách từ mục 4 của handoff 2026-12-25-01 |
| #1, #10, #22 | carried (Giữ 0) | Không có tiến triển mới sau handoff trước |
| #98 | carried (Giữ 0) | Có số đo mới cho phần dense + sparse ở R20; chưa bình luận vào issue |
| #97 | carried (Giữ 0) | Mở trong ngày, việc của phiên `kien-truc` |
| #5, #9, #84, #87, #88, #92, #93, #94 | carried (Giữ 1) | Việc của phiên khác |
| #11, #14, #15, #16, #19, #20, #23, #24, #25, #27, #28, #29, #32, #35, #36, #37, #38, #39, #68 | quá hạn | Chờ chủ dự án duyệt đề xuất ở handoff 2026-12-24-01 mục 4 |

## 5. Quyết định mới (chủ dự án, 25/12)
- Dàn ý LD-06, LD-24b và câu hỏi Q37 đến Q52 đã được duyệt. 16 câu ngắn thì chưa.
- Giữ cách C, ngưỡng 2000. Ghi khuyến nghị vào R20: so lại hai model khi đo SC-007 trên cả kho, có cả câu đủ ý và câu ngắn.
- Chủ dự án nói duyệt spec 001, 002 và sẽ tự đổi dòng `Status`; lúc viết handoff này hai file vẫn ghi Draft.

## 6. Việc tiếp theo
1. Chủ dự án đổi `Status` của spec 001, 002 và quyết mở PR cho nhánh này.
2. Làm nốt T012 và T033 — bắt đầu từ: CLI theo `specs/002-ingestion-v2/contracts/cli.md`, đọc manifest, chặn chunk lỗi schema, ba ngưỡng từ biến môi trường.
3. #96: B4 đưa cảnh báo `pdf_table_raw` vào hàng đợi duyệt.

## 7. Phiên sau cần biết
- Các câu còn trượt chủ yếu do người hỏi dùng từ khác luật, hoặc nhiều văn bản cùng chủ đề (#95). Agent đề nghị chưa thử biến thể của C;
  viết lại câu hỏi và reranker có thể có ích hơn, nhưng chưa đo.
- Trộn sparse của BGE-M3 bằng RRF làm giảm top-5 của Vietnamese_Embedding. Đổi model thì phải xem lại cách trộn (#98).
- Vietnamese_Embedding không có phần sparse; giữ sparse của BGE-M3 nghĩa là chạy hai model.
- Model đã tải nằm trong cache HuggingFace của máy dev, bản `dea33aa1ab33`. Vector lưu riêng ở `buoc3/vector_viet.sqlite`.
- Quy tắc `STATE.md` chia theo phiên đang nằm ở nhánh `ide/chore-state-phien`, chưa vào `main`. Khi ghép, lấy khối `parser` của nhánh này và
  phần còn lại của nhánh kia.
