# Phân vai model và agent

Gói đang dùng: **Claude Pro** (Claude Code) và **Antigravity Pro**. Hạn mức của Claude Pro hẹp, nên Opus chỉ dùng để
điều phối và quyết định; phần viết code khối lượng lớn giao cho agent con rẻ hơn hoặc cho Antigravity.

## 1. Điều phối viên (phiên chính Claude Code)

| Model | Effort | Khi nào |
|---|---|---|
| Opus | **medium** (mặc định) | Đọc spec/tasks, chia việc, giao agent con, gộp kết quả, chạy skill `handoff` cuối phiên |
| Opus | **high** | `/speckit-plan`, `/speckit-analyze`; thiết kế kiến trúc, schema dữ liệu; logic pháp lý (hiệu lực, viện dẫn, xung đột, file 5); debug lỗi khó tái hiện; review trước khi merge PR vào `main` |

Đổi bằng `/model` và `/effort` trong phiên. Điều phối viên **không** tự viết khối code lớn; nó giao cho `implementer`.

## 2. Agent con (`.Agent/agents/`)

| Agent | Model | Effort | Việc |
|---|---|---|---|
| `explorer` | haiku | low | Tìm file, đọc code, trả lời "X nằm ở đâu, gọi thế nào"; chỉ đọc |
| `test-runner` | haiku | low | Chạy test/eval offline, tóm tắt lỗi; không sửa code |
| `implementer` | sonnet | medium | Làm **một** task trong `tasks.md` kèm test, trong worktree `.worktrees/<nhánh>` |
| `data-auditor` | sonnet | medium | Kiểm dữ liệu theo chuẩn file 4 / spec 001: đếm, đối chiếu schema, phát hiện giá trị giả |
| `reviewer` | sonnet | high | Review diff so với spec, constitution và file 5; chỉ báo lỗi, không sửa |

Quy tắc chọn:
- Task cơ học, rõ ràng (đổi tên, thêm trường, viết test theo mẫu) → `implementer`.
- Task đụng logic pháp lý hoặc nhiều module → điều phối viên (Opus, high) viết plan chi tiết trước, rồi mới giao `implementer`.
- Không giao hai agent sửa cùng một file cùng lúc; task song song phải khác file (đánh dấu `[P]` trong `tasks.md`).

## 3. Antigravity Pro (Gemini và các model có trong gói)

Dùng để tiết kiệm hạn mức Claude và chạy song song:
- Frontend `fe/` (upload, hiển thị giả thuyết, memory UI).
- Task `[P]` độc lập, ít đụng logic pháp lý (script đo, bộ dữ liệu eval, tài liệu).
- Review lần hai (second opinion) cho plan hoặc diff lớn.

Điều phối viên giao job cho Antigravity không cần người dán tay: `python .Agent/scripts/dispatch.py <worktree> <card.md>
--role <vai>` gọi `agy -p` (Antigravity CLI) trong `.worktrees/<worktree>`, chọn model theo `.Agent/agy/model_chains.json`
và quota (`dispatch.py --usage`), báo cáo JSON về `.handoff/inbox/`. Worker bị chặn bởi `.Agent/scripts/agy_gate.py`
(hook `.Agent/hooks.json`): không sửa cấu hình agent, không đọc `.env`, không push; ngoài repo chỉ ghi vào thư mục
`--write-allow`. Chỉ giao khi chủ dự án đã duyệt plan chia việc. Chỉ dùng model Gemini của Antigravity (chủ dự án chốt
2026-12-21: không dùng Claude/GPT trong Antigravity); việc Gemini không làm được thì giao subagent Claude Pro. Chạy nền
(`agy -p`) chỉ có `search_web`, không mở được trang: kết quả tìm kiếm có tiêu đề khớp văn bản được coi là bằng chứng,
kèm ghi URL và tiêu đề để kiểm lại.

Antigravity đọc cùng skills spec-kit (`.agents/skills` → `.Agent/skills`) và rules (`.Agent/rules`). Code sinh từ
**Google AI Studio** (không phải Antigravity) đi nhánh `ais/*`: xem `.Agent/rules/branching.md`.

## 4. Giao job, worktree, theo dõi

Bảng trên là **mặc định**; khi giao từng job, điều phối viên chọn loại/agent cụ thể và ghi vào `tasks.md`. Cách giao, khóa
worktree, worktree con cho job song song hoặc công cụ ngoài Claude Code, theo dõi bằng `status.py`: `.Agent/rules/jobs.md`.

## 5. Lời gọi LLM trong ứng dụng (khác với agent lập trình)

Model dùng **bên trong sản phẩm** không theo bảng này. Theo constitution (v1.3.0, nguyên tắc VI và Ràng buộc kỹ thuật):
model open-weight tự host trên VM GCP cho bước khối lượng lớn, OpenAI cho bước cần model mạnh/dự phòng/đối chứng, gọi qua
một adapter tương thích OpenAI, chọn theo số đo eval (#36). Không gửi tài liệu người dùng tới API có máy chủ tại Trung Quốc.
