---
id: YYYY-MM-DD-NN
prev: YYYY-MM-DD-NN-slug.md
phien: <mã phiên trong STATE.md: crawl | parser | kien-truc | kiem-pr>
branch: ide/NNN-ten (worktree .worktrees/NNN-ten) | main
spec: NNN-ten | —
commits: <hash đầu>..<hash cuối> | PR #n
author: Claude Code (Opus/Sonnet) | Antigravity | <người>
---

# Handoff YYYY-MM-DD-NN: <tiêu đề ngắn>

## 1. Mục tiêu phiên
<1–2 dòng: định làm gì, thuộc spec/task nào.>

## 2. Đã làm
- <kết quả> (commit `abc1234` / PR #n)

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `python -m unittest discover -s tests` | 212/212 | — |

Không chạy được / chưa chạy: <ghi rõ, hoặc "không có">.

## 4. Rà soát issue (mọi issue open/scheduled trên GitHub và trong docs/issues.md phải có một dòng)
| ID | Hành động | Ghi chú |
|---|---|---|
| #N hoặc ISS-000 | closed / scheduled → specs/NNN Txxx / carried (Giữ n) / accepted / touched / opened | <lý do, bằng chứng> |

## 5. Quyết định mới
- <quyết định> (ai quyết, vì sao). "Không có" nếu không có.

## 6. Việc tiếp theo
1. <việc> — bắt đầu từ: <lệnh / file / task ID>

## 7. Phiên sau cần biết
- <rủi ro, bẫy, việc dở dang chưa commit>. "Không có" nếu không có.
