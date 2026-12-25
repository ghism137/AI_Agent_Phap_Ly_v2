# CLAUDE.md

Đọc `AGENTS.md` trước: thứ tự đọc, luật làm việc và quy tắc code chung cho mọi agent nằm ở đó. Dưới đây chỉ là phần
riêng của Claude Code.

- Phiên chính là **điều phối viên** (Opus): chia job, giao agent con trong `.Agent/agents/`, cập nhật trạng thái job
  trong `tasks.md`. Chọn model và effort: `.Agent/rules/model-routing.md`.
- Tạo worktree bằng `python .Agent/scripts/wt.py`, **không** dùng `isolation: "worktree"` khi gọi agent con; đưa đường
  dẫn tuyệt đối vào lời giao việc. Xem tình hình: `python .Agent/scripts/status.py`.
- Cấu hình agent chỉ nằm trong `.Agent/`. `.claude` và `.agents` là junction trỏ tới `.Agent`; sau khi clone chạy
  `.Agent\setup-links.ps1` (junction + hook commit).
- Cuối phiên: skill `handoff` (ghi handoff, rà soát issue, cập nhật khối của phiên mình trong `STATE.md`).
- Tài liệu nguồn của spec nằm ngoài repo, ở `../Doc_for_v2/`.
