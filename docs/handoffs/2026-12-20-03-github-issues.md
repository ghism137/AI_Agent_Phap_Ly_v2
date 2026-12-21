---
id: 2026-12-20-03
prev: 2026-12-20-02-fresh-identity-data-audit.md
branch: ide/chore-gh-issues (worktree .worktrees/chore-gh-issues) → PR vào main
spec: 001-data-contract
commits: 1bc1b09..(commit của PR này)
author: Claude Code (Opus)
---

# Handoff 2026-12-20-03: tên dự án, chuyển sổ issue lên GitHub

## 1. Mục tiêu phiên
Đặt tên dự án, merge PR #2, chuyển nhóm vấn đề dữ liệu lao động lên GitHub Issues thành issue cha + sub-issue.

## 2. Đã làm
- Tên dự án "Trợ lý luật dân sự"; repo đổi thành `ghism137/tro-ly-luat-dan-su` (`gh repo rename`, link cũ tự chuyển
  hướng). PR #2 đã merge (`1bc1b09`).
- GitHub: 14 label (`P1`–`P3`, `data`, `code`, `decision`, `env`, `process`, `legacy`, `epic`, `stale`, `spec:001`,
  `spec:002`, `spec:011`). Issue #1 (chủ dự án tạo) thành issue cha có mô tả, thứ tự xử lý; 9 sub-issue #3–#11.
- `docs/issues.md`: GitHub là nơi chính; 9 dòng đã chuyển thay bằng bảng đổi mã; 18 dòng chưa chuyển giữ nguyên.
- Skill `handoff`: đọc và cập nhật issue qua `gh`; `Giữ` của issue GitHub tính từ các handoff; quá hạn → label `stale`.

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `gh api repos/ghism137/tro-ly-luat-dan-su/issues/1/sub_issues` | 9 sub-issue #3–#11, đều open | — |

Không chạy test (chỉ đổi tài liệu).

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| ISS-001→#3, 002→#4, 003→#5, 021→#6, 022→#7, 023→#8, 024→#9, 025→#10, 026→#11 | opened (chuyển lên GitHub) | Sub-issue của #1 |
| ISS-004…020, ISS-027 | carried | Cùng ngày mở, `Giữ` không tăng; chuyển lên GitHub sau khi thảo luận nhóm dữ liệu |

## 5. Quyết định mới
- GitHub Issues là nơi theo dõi chính; `docs/issues.md` chỉ còn đổi mã và các dòng chưa chuyển (chủ dự án, 20/12).
- Tên dự án "Trợ lý luật dân sự", repo `tro-ly-luat-dan-su` (chủ dự án, 20/12).

## 6. Việc tiếp theo
1. Thảo luận từng sub-issue của #1 ngay trên GitHub — bắt đầu từ #3 (ngày giả) và #8 (văn bản hết hiệu lực).
2. Chuyển ISS-004…020, 027 lên GitHub (label `decision`/`env`/`legacy`/`code`).
3. Chủ dự án chạy `gh auth refresh -s project` để agent thêm issue vào Project board.

## 7. Phiên sau cần biết
- Token `gh` chưa có quyền `project`; chưa thêm issue nào vào Project board.
- Thao tác lên GitHub là công khai (repo public).
