---
id: 2026-12-20-04
prev: 2026-12-20-03-github-issues.md
branch: ide/chore-migrate-issues → PR vào main
spec: —
commits: 546d48f..(commit của PR này)
author: Claude Code (Opus)
---

# Handoff 2026-12-20-04: chuyển toàn bộ sổ issue lên GitHub

## 1. Mục tiêu phiên
Đổi tên Project, thống nhất thang ưu tiên, chuyển 18 vấn đề còn lại trong `docs/issues.md` lên GitHub.

## 2. Đã làm
- Project #5 đổi tên "Trợ lý luật dân sự". Thang ưu tiên P0/P1/P2 cho label và trường Priority (PR #13).
- Tạo 2 issue cha: #14 câu hỏi thiết kế cần chốt (sub-issue #16–#23), #15 nợ kỹ thuật từ bản trước (#26–#30).
  Issue riêng: #24, #25, #31, #32, #33. Label mới `spec:003`…`spec:010`.
- Toàn bộ 30 issue có trên board với Priority. `docs/issues.md` chỉ còn bảng đổi mã ISS-NNN → #N (27 dòng).

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `gh project item-list 5 --owner ghism137` | 30 item, đều có Priority | — |
| `gh api repos/.../issues/{14,15}/sub_issues` | #14: 8 sub-issue; #15: 5 sub-issue | — |

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| ISS-004…011 → #16–#23 | opened (chuyển) | Sub-issue của #14 |
| ISS-014…018 → #26–#30 | opened (chuyển) | Sub-issue của #15 |
| ISS-012 → #24, 013 → #25, 019 → #31, 020 → #32, 027 → #33 | opened (chuyển) | Issue riêng |
| #1, #3–#11 | carried | Cùng ngày mở; chờ thảo luận |

## 5. Quyết định mới
- Toàn bộ sổ issue nằm trên GitHub; `docs/issues.md` chỉ là bảng đổi mã (chủ dự án, 20/12).
- Thang ưu tiên P0/P1/P2 theo board (chủ dự án, 20/12).

## 6. Việc tiếp theo
1. Thảo luận #3 và #8 (hiệu lực dữ liệu lao động) trên GitHub.
2. Chốt #16–#19 (câu hỏi của spec MVP) rồi `/speckit-clarify`.

## 7. Phiên sau cần biết
- Board có workflow tự thêm issue mới; `gh project item-add` cho issue đã có trên board sẽ báo lỗi "Content already
  exists", bỏ qua lỗi đó rồi đặt Priority.
