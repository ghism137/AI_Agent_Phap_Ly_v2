---
id: 2026-12-20-05
prev: 2026-12-20-04-migrate-issues.md
branch: ide/chore-infra-decisions → PR vào main
spec: —
commits: 1fbbbd6..(commit của PR này)
author: Claude Code (Opus)
---

# Handoff 2026-12-20-05: chốt hướng hệ thống (GCP, model tự host, pipeline rà soát)

## 1. Mục tiêu phiên
Tạm gác nhóm dữ liệu, thảo luận vấn đề tổng thể: phạm vi, độ trễ, chi phí, kiến trúc, riêng tư, đánh giá.

## 2. Đã làm
- Ghi trên #1: nhóm dữ liệu lao động (#3–#11) tạm gác.
- Constitution v1.2.0: nguyên tắc VI đổi sang mức riêng tư cho đồ án (regex PII, không NER, rò rỉ đo nhưng không là
  gate; tài liệu người dùng ưu tiên model tự host, API ngoài chỉ OpenAI, không gửi tới API có máy chủ tại Trung Quốc);
  Ràng buộc kỹ thuật thêm GCP, chiến lược model, ngân sách, giữ đủ UC1–UC7, ưu tiên kiểm soát kiến trúc.
- Quyết định ghi trên issue: #16 rerank trên GPU GCP; #19 entailment làm ngay bằng model tự host; #20 phiên trong tiến
  trình, TTL 24 giờ; #21 đọc vbpl.vn + cache; #22 scan qua VLM/OCR tự host, che PII sau OCR; #23 SQLite một người dùng.
- Issue mới dưới #14: #35 hạ tầng GCP, #36 chiến lược model, #37 pipeline rà soát, #38 checklist và bảng chủ đề →
  quy định, #39 bộ eval hợp đồng tổng hợp, #40 CI cho mọi PR.
- `.Agent/rules/model-routing.md` mục 5 theo chiến lược model mới.

## 3. Kiểm tra và số đo
Không chạy test (chỉ đổi tài liệu và issue). Giá GCP và model lấy từ trang chính thức của GCP và trang tổng hợp, chưa
đối chiếu bảng giá chính thức của nhà cung cấp model.

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #16, #19, #20, #21, #22, #23 | touched | Đã quyết; còn chép vào spec bằng `/speckit-clarify` rồi đóng |
| #35–#40 | opened | Sub-issue của #14 |
| #1, #3–#11 | carried | Chủ dự án tạm gác |
| Các issue còn lại | carried | Cùng ngày mở |

## 5. Quyết định mới (chủ dự án, 20/12)
- Giữ đủ UC1–UC7; hạ mức chất lượng/bảo mật từng phần thay vì cắt tính năng. Tốc độ và độ chính xác vẫn là yêu cầu;
  độ chính xác đo bằng eval.
- VPS trên GCP; model open-weight tự host là chính, OpenAI (~20 USD sẵn có + tối đa 30–40 USD) cho model mạnh/dự phòng.
- Thời gian hơn 2 tháng; ưu tiên chất lượng kiến trúc và khả năng kiểm soát.

## 6. Việc tiếp theo
1. #35: nâng billing GCP, chọn region, xin quota GPU — chủ dự án làm trên console.
2. #40: GitHub Actions chạy test offline, đặt làm required check — bắt đầu từ `be/tests`.
3. `/speckit-clarify` spec 007 với #37 (pipeline rà soát).

## 7. Phiên sau cần biết
- Tài khoản GCP dùng thử không gắn được GPU; phải nâng lên tài khoản trả phí (credit còn lại vẫn dùng được, cần kiểm
  trên trang billing).
- #17 (lưu file gốc) và #18 (router) chưa quyết.
