---
id: 2026-12-22-01
prev: 2026-12-21-02-agy-dispatch-data-audit.md
branch: main (qua PR #49, #53, #61, #63, #64, #67)
spec: —
commits: fbdb887 (commit gốc mới) .. 307802b | PR #49, #53, #54, #55, #57, #61, #63, #64, #67
author: Claude Code (Opus; Sonnet cho #61; Gemini Hydrogen thử skill review-pr)
---

# Handoff 2026-12-22-01: cổng kiểm repo, gỡ bộ tính toán v1, gộp lịch sử main

## 1. Mục tiêu phiên
Merge spec 002 (PR #49); dựng cổng kiểm PR (bot GitHub); gỡ bộ tính toán v1 (#52); gộp lịch sử `main` thành một commit
mang tên chủ dự án (#51).

## 2. Đã làm
- **PR #49 merge** (spec 002: dữ liệu chia theo việc, hạ tầng `agy`, handoff 12-21-02).
- **Cổng kiểm repo** (PR #53, #63):
  - `.github/CODEOWNERS`.
  - `guard.yml` với 2 job: `secrets` (gitleaks) và `commit-rules` (nhánh `ide/*`, trailer `Job:`/`Agent:`).
  - `dependabot.yml`: pip `be/`, npm `fe/`, actions; nhóm `langgraph*` riêng; gói ML chỉ nhận bản vá.
  - `.coderabbit.yaml`.
- **Ngoài repo (API, chủ dự án cho phép):**
  - Ruleset `main-guard`:
    - 1 duyệt của code owner, duyệt lại khi có push mới;
    - cấm xóa, cấm force push;
    - bắt các check `backend-tests`, `secrets`, `commit-rules`;
    - admin bypass qua PR.
  - Dependabot alerts và security updates đã bật.
  - App CodeRabbit đã cài (chủ dự án). Repo public nên miễn phí; nó bỏ qua PR lớn.
- **Vá phụ thuộc:**
  - Đã merge: #54 (`source-map-js`), #55 (`vite` 8.4.5, build thử OK), #57 (`langgraph-sdk` 0.4.6), #63 (`langgraph` 1.2.14, đóng alert GHSA-3fx2-cqw9-xr3c).
  - #56, #60 đóng: không cài được và nâng nhiều bản lớn cùng lúc. Việc nâng lớn chuyển sang #68.
- **Gỡ bộ tính toán v1 (PR #61, #52):**
  - Phần gỡ:
    - `be/rules/`, `be/legal_tools/`, router tool, cùng test và eval của chúng;
    - nút `tool`/`ask_user` của agent (bỏ interrupt/resume).
  - Câu hỏi tính tiền đi RAG, code nối `CALC_NOTICE` sau validate. API có khóa `calculation`, frontend bỏ `ToolCard`.
  - Viết lại `qdrant_store.py` và `docker-compose.yml` (ghim Qdrant v1.19.1). Xóa `be/retrieval.py` vì nó chứa đường dẫn máy cá nhân.
  - Bài học ghi vào `specs/006-numeric-check/spec.md`.
- **Skill `review-pr` (PR #64):**
  - `.Agent/skills/review-pr/SKILL.md`: Markdown cộng shell, mọi model dùng được.
  - `.Agent/scripts/pr_bundle.py`: gom PR cho model không chạy được `gh`.
  - Đã thử với Gemini Hydrogen-medium trên #58; 3 góp ý của nó đã sửa vào skill.
- **Hook `.Agent/hooks/pre-commit`** chặn commit trên `main`/`master` ở máy (PR #64); luật ghi ở `branching.md` mục 6.
- **Gộp lịch sử `main` (#51):**
  - Lịch sử gộp thành commit gốc `fbdb887` mang tên chủ dự án (email noreply), cây file giống hệt `a2fcbc1`.
  - Force push với bảo vệ tạm tắt, bật lại ngay sau. Bản lưu lịch sử cũ là git bundle ngoài repo.
  - Gitleaks quét lại toàn repo và báo nhầm `STORAGE_KEY`; sửa ở PR #67.
- **Ngoài repo:** `bot_github_hd.md`, hướng dẫn dùng bot và skill review cho chủ dự án, đặt ở thư mục cha.

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `uv run --no-project --with-requirements <req-ci> python -m unittest discover -s tests` (trong `be/`, sau #61) | 146 OK, 1 skip; `DATA_ROOT` rỗng: 146 OK, 17 skip | — |
| Cùng lệnh, `langgraph` 1.2.14 | 146 OK, 1 skip | — |
| `npm ci && npm run build` (`fe/`, vite 8.4.5) | OK | — |
| CI `main` sau #67 | `ci` xanh, `guard` xanh | GitHub Actions |
| Skill `review-pr` bằng Gemini Hydrogen-medium, PR #58 | Đúng mẫu, kết luận "Nên merge", khoảng 73k token | `.handoff/reviews/pr-58/review-gemini.md` (không commit) |

Không chạy được hoặc chưa chạy: `docker compose` với image Qdrant mới; eval có LLM sau khi gỡ tool.

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #52 | closed | PR #61 |
| #51 | closed | Commit gốc `fbdb887`; danh sách contributor của GitHub cập nhật khi cache làm mới |
| #26, #33 | accepted (not planned) | Bộ tính toán v1 đã gỡ; bài học ở spec 006 (chủ dự án quyết 21/12) |
| #68 | opened | Nâng gói Python lớn cần chạy thử trên VM (P2, env) |
| #25 | touched | `docker-compose.yml` ghim Qdrant v1.19.1, chưa chạy thật |
| #15 | touched | Epic nợ cũ: #26, #33 đóng nhờ gỡ bộ tính toán |
| #1, #3, #4, #5, #6, #7, #8, #9, #10 | carried (Giữ 2) | Chờ T045 (DD, CH1, CH2, LD) và áp hiệu lực T044; quota Gemini đã hồi |
| #21 | carried (Giữ 2) | Bằng chứng `search_web` đang dùng cho T045; chưa đổi |
| #11, #14, #16, #18, #19, #20, #22, #23, #24, #27, #28, #29, #30, #32, #35, #36, #37, #38, #39 | carried (Giữ 2) | Chưa đụng trong phiên; còn hợp lệ |

## 5. Quyết định mới (chủ dự án, 21–22/12)
- Gỡ toàn bộ bộ tính toán v1 vì công thức ghi cứng, thiếu nhiều trường hợp. Câu hỏi tính tiền trả điều luật cộng công thức.
- Không tạo repo mới; gộp lịch sử `main` thành một commit mang tên chủ dự án. Không quan tâm lịch sử trên máy người khác. Giảng viên chấm bằng hỏi đáp, không chấm qua GitHub.
- Cộng tác: chỉ còn tài khoản `tupeueong` (quyền Write); AChingNoLu không tham gia. Mọi PR cần chủ dự án duyệt.
- Giữ CodeRabbit (miễn phí với repo public) cùng skill `review-pr` do chủ dự án tự gọi.

## 6. Việc tiếp theo
1. Chạy nốt 4 thẻ T045 bằng Gemini Hydrogen-medium, mỗi lần một thẻ. Bắt đầu từ `.handoff/002-ingestion-v2/cards/T045h-{DD,CH1,CH2}.md` và `T045-LD.md`; chép thẻ vào worktree mới rồi chạy `python .Agent/scripts/dispatch.py --model gemini-4-hydrogen-medium <worktree> <thẻ>`.
2. Áp bảng hiệu lực `Data/Data_Raw_n_Processing/danh_gia/hieu_luc_*_ra.csv` vào `danh_gia_raw.csv`, kiểm mẫu, trình chủ dự án duyệt dùng/bỏ (T044).
3. Gộp đề xuất T045 rồi cập nhật `catalog.csv` và file 4 (`../Doc_for_v2/`).

## 7. Phiên sau cần biết
- `main` có lịch sử mới. Clone hoặc worktree cũ phải `git fetch` rồi `git reset --hard origin/main`; nhánh tạo trước 22/12 không còn chung gốc với `main`.
- Thẻ T045 và log `agy` của spec 002 nằm ở `.handoff/002-ingestion-v2/` của bản checkout chính (gitignored).
- Merge PR của chính chủ dự án cần bypass (`gh pr merge <n> --merge --admin`), vì tác giả không tự duyệt được PR của mình.
- Máy cộng tác viên phải chạy `.Agent\setup-links.ps1` để có hook `pre-commit` và `commit-msg`.
- File cấu hình `~/.gemini/config/hooks.json` toàn cục vẫn trỏ tới đường dẫn của dự án khác nên hook toàn cục không chạy; gate của repo này vẫn chạy qua `.agents/hooks.json`.
