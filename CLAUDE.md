# CLAUDE.md

Đọc theo thứ tự ở đầu mỗi phiên:
1. `AGENTS.md`: dự án, cấu trúc repo, quy tắc làm việc.
2. `.specify/memory/constitution.md`: nguyên tắc v2 (đứng trên mọi hướng dẫn khác).
3. `STATE.md`: trạng thái hiện tại; `docs/plan.md`: kế hoạch tổng hợp (đọc khi cần hướng đi, ngân sách, lộ trình).
4. `.Agent/rules/`: phân vai model/agent (`model-routing.md`), repo/nhánh/CI (`branching.md`), mục/job/worktree (`jobs.md`).
5. `docs/issues.md` khi cần biết vấn đề đang mở; handoff mới nhất (link trong `STATE.md`) khi tiếp nối việc dở.

Cấu hình agent chỉ nằm trong `.Agent/` (skills spec-kit, agents, rules, workflows). `.claude` và `.agents` là junction trỏ
tới `.Agent`; sau khi clone chạy `.Agent\setup-links.ps1` (junction + hook commit). Worktree chỉ tạo bằng
`python .Agent/scripts/wt.py`; trạng thái mọi mục/job: `python .Agent/scripts/status.py`.

Cuối phiên: skill `handoff` (ghi handoff, rà soát issue, ghi đè `STATE.md`).

Spec v2 nằm trong `specs/`; tài liệu nguồn v2 nằm ngoài repo, ở `../Doc_for_v2/`.
