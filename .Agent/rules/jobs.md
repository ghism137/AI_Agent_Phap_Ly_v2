# Mục, job, worktree và agent

Một **mục** = một spec hoặc một bản sửa = một nhánh `ide/<mục>` = một worktree `.worktrees/<mục>`.
Một **job** = một phần việc trong mục, giao cho đúng một agent. Phần lớn luật dưới đây do script ép; chữ chỉ còn ở chỗ
script không làm được.

## Mỗi thông tin một nơi

| Thông tin | Nơi | Ai ghi |
|---|---|---|
| Mục, người trong nhóm phụ trách | Issue của mục trên Project #5 (trường `Branch`, `Owner`) | Người mở mục |
| Job trong mục: loại, agent, trạng thái | `specs/NNN-*/tasks.md` trên nhánh mục | **Chỉ điều phối viên** |
| Ai đang ghi vào worktree | `.worktrees/<mục>/.lease` (không commit) | `wt.py claim/release` |
| Commit thuộc job nào, agent nào | Trailer `Job:` / `Agent:` ở đoạn cuối message | Hook `commit-msg` chặn nếu thiếu |
| Phiên nào giữ vai trò gì, đang dở gì | Khối `phien:<mã>` trong `STATE.md` | Chỉ phiên đó |
| Tổng hợp tất cả | Khối số liệu trong `STATE.md` | `status.py --write` |

Dòng job trong `tasks.md`: `- [ ] T012 [P] [US1] [code@sonnet] [chạy] Mô tả`. Loại: plan, search, think, code, test,
review. Trạng thái: `giao` → `chạy` → `review` → `[X]` (xong); `kẹt` khi dừng vì thiếu quyết định/thông tin.

## Luật (chỉ những gì script không ép được)

1. **Chỉ điều phối viên giao job và sửa trạng thái trong `tasks.md`.** Mỗi mục chỉ một phiên Opus điều phối tại một lúc.
   Vì sao: agent khác nhau (Claude, Gemini, GPT) không thấy ngữ cảnh của nhau; một nơi ghi thì không lệch.
2. **Agent không tự tạo worktree**, kể cả `isolation: "worktree"` của Claude Code. Điều phối viên tạo bằng `wt.py`, đưa
   đường dẫn tuyệt đối vào lời giao việc. Vì sao: worktree tự động có thể rơi vào `.claude/` (= `.Agent/`).
3. **Một worktree, một bên ghi tại một lúc.** Job song song (`[P]`) hoặc job giao cho công cụ ngoài Claude Code
   (Antigravity/Gemini, GPT) → worktree con `wt.py child <mục> <job>`; xong thì `wt.py merge-child`.
4. **Kết quả để ở chỗ cố định**: commit trên nhánh của job; ghi chú dài (search, think) ở `specs/NNN-*/notes/<job>.md`.

## Lệnh

```bash
python .Agent/scripts/wt.py new 003-ocr                     # mục mới, từ origin/main
python .Agent/scripts/wt.py claim 003-ocr --agent sonnet --job T004
python .Agent/scripts/wt.py child 003-ocr T05               # job song song / công cụ ngoài
python .Agent/scripts/wt.py merge-child 003-ocr T05
python .Agent/scripts/wt.py release 003-ocr
python .Agent/scripts/wt.py sync 003-ocr                    # R-sync, xem branching.md
python .Agent/scripts/wt.py list
python .Agent/scripts/wt.py prune [--yes]                   # gỡ worktree có PR đã merge
python .Agent/scripts/status.py [--write]                   # bảng tổng hợp; --write ghi vào STATE.md
```

Khóa quá 2 giờ, job `kẹt`, commit thiếu `Job:`, job có commit nhưng `tasks.md` chưa ghi trạng thái, nhánh lệch main:
`status.py` liệt kê ở mục Cảnh báo. Việc ngoài spec ghi `Job: chore`.
