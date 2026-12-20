---
id: 2026-12-20-06
prev: 2026-12-20-05-system-decisions.md
branch: ide/chore-worktree-mgmt (worktree .worktrees/chore-worktree-mgmt) → PR vào main
spec: —
commits: 2954285..(commit của PR này)
author: Claude Code (Opus)
---

# Handoff 2026-12-20-06: quản lý mục/job/worktree, CI là cổng vào main, STATE.md hai tầng

## 1. Mục tiêu phiên
Kế hoạch tổng hợp ra Google Drive và `docs/plan.md` (PR #42). Sau đó chốt cách quản lý nhiều worktree × nhiều job ×
nhiều agent (Claude, Gemini, GPT); hai luật chống lệch `main` và cổng CI; khung STATE.md cho cả người duyệt lẫn agent.

## 2. Đã làm
- Kế hoạch tổng hợp: `docs/plan.md` (PR #42) và bản đọc trên Google Drive của chủ dự án. Repo là bản gốc.
- `.Agent/scripts/wt.py`: `new`, `child`, `claim`/`release` (khóa ghi `.lease`, hết hạn 2 giờ), `sync`, `merge-child`,
  `list`, `prune` (chỉ gỡ khi PR đã merge hoặc nhánh remote đã xóa; worktree mới tạo không bị gỡ).
- `.Agent/scripts/status.py`: gom nhánh `ide/*`, worktree, khóa, job trong `tasks.md`, trailer commit, PR, CI, issue →
  khối số liệu trong STATE.md (`--write`). Nhánh con `ide/<mục>--<job>` hiện dưới nhánh mục.
- Hook `.Agent/hooks/commit-msg`: commit trên `ide/*` phải có trailer `Job:` và `Agent:`. Cài qua `setup-links.ps1`
  (`core.hooksPath`). `.gitattributes` giữ LF cho hook.
- Định dạng job trong `tasks.md`: `[role@agent] [trạng thái]` (mẫu spec-kit và skill `speckit-tasks` đã ghi).
- Rules: thêm `jobs.md` (4 luật, còn lại do script ép); viết gọn `branching.md` (thêm R-sync, R-gate, nhánh con);
  `model-routing.md` mục 4 trỏ sang `jobs.md`. Agent `implementer` không tự tạo worktree, không sửa `tasks.md`, ghi trailer.
- CI `.github/workflows/ci.yml` (job `backend-tests`): test offline backend, không cài torch/FlagEmbedding/scikit-learn (#40).
- STATE.md khung mới: tóm tắt → cần quyết → số liệu tự sinh → đi sâu (link) → chi tiết cho agent. Skill `handoff` bước 4
  ghi theo khung này.

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `uv run --no-project --python 3.14 --with-requirements <req không torch> python -m unittest discover -s tests` (trong `be/`) | 212/212 OK, 9 giây | — |
| Vòng thử `wt.py` + hook + `status.py` trên bản clone tạm (new, claim bị chặn lần hai, child, commit thiếu trailer bị chặn, merge-child, release, prune) | Đúng sau 4 lần sửa (xem mục 7) | — |
| `python .Agent/scripts/status.py --write` trên repo thật | Sinh khối số liệu | `STATE.md` |

Chưa chạy: CI trên GitHub (chạy lần đầu ở PR này); `fe/` chưa có trong CI.

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #40 | closed (qua PR này) | CI test offline; check bắt buộc đặt sau khi job chạy lần đầu |
| #1, #3–#11 | carried | Chủ dự án tạm gác |
| Các issue còn lại | carried | Cùng ngày với handoff trước, không tăng Giữ |

## 5. Quyết định mới (chủ dự án, 20/12)
- Khung STATE.md: tóm tắt trạng thái ở đầu, chi tiết bằng link tới handoff/file ghi chép.
- Quản lý job: một nơi cho mỗi thông tin (Project #5 cho mục, `tasks.md` cho job, `.lease` cho khóa, trailer cho commit),
  script gom vào STATE.md.
- Ít rule: chỉ đặt rule cho chỗ đã hỏng hoặc khó gỡ; ép bằng công cụ trước, chữ sau; mỗi sự thật một nơi.
- Việc chia job cụ thể (loại, agent) quyết khi bắt tay vào từng mục, không cố định trước.

## 6. Việc tiếp theo
1. Chủ dự án chia vai 3 thành viên → điền trường `Owner` trên Project #5 và `docs/plan.md` mục 10.
2. #35: nâng billing tài khoản GCP thứ nhất, xin quota L4.
3. `/speckit-clarify` spec 001 — bắt đầu bằng `python .Agent/scripts/wt.py new 001-data-contract`.

## 7. Phiên sau cần biết
- Máy đã clone trước PR này phải chạy lại `.Agent\setup-links.ps1` (hoặc `git config core.hooksPath .Agent/hooks`) để có hook.
- Trailer phải nằm **cùng đoạn cuối**: `-m "Job: T1" -m "Agent: x"` tạo hai đoạn → hook chặn. Dùng một `-m` có xuống dòng.
- Python coi `\x1e`/`\x1f` là khoảng trắng (`str.strip()` cắt mất): `status.py` dùng dấu phân cách bằng chữ.
- `status.py` chỉ thấy `tasks.md` của người khác khi nhánh đã đẩy lên `origin`.
