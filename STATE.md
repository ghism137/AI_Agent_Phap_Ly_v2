# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-22 · **Handoff mới nhất:** [2026-12-22-01-repo-guard-history](docs/handoffs/2026-12-22-01-repo-guard-history.md)

## Tóm tắt

- **Pha:** spec 002 đã vào `main` (PR #49); dữ liệu ngoài repo theo việc `danh_muc/ nhap/ xu_ly/ van_ban/ bieu_mau/`; T044/T045 dở (chờ chạy tiếp bằng Gemini).
- **Vừa xong:** cổng kiểm PR (ruleset `main-guard`, CODEOWNERS, gitleaks, kiểm trailer, Dependabot, CodeRabbit, skill `review-pr`); gỡ bộ tính toán v1 (#52, PR #61); `main` gộp thành một commit gốc mang tên chủ dự án (#51).
- **Tiếp theo:** T045 DD, CH1, CH2, LD (Hydrogen-medium); áp hiệu lực + duyệt T044 (#1); cập nhật `catalog.csv` và file 4.
- **Rủi ro chính:** dữ liệu lao động chưa sạch (#1, #3–#10); bằng chứng hiệu lực chỉ là kết quả tìm kiếm (#21); gói Python lớn chưa nâng (#68).

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| — | Duyệt danh sách dùng/bỏ 375 file lao động cũ sau khi áp hiệu lực (T044), trước khi xóa `Data_Raw_n_Processing/` |
| #35 | Nâng billing tài khoản GCP thứ nhất, xin quota L4 ở `us-central1` |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? (nhánh `ais/*` phải tách từ `main` mới sau 22/12) |
| — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5); hiện chỉ tài khoản `tupeueong` cộng tác (quyền Write) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-22 00:08, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 32 issue mở · P0 mở 14 · chờ quyết 11 · quá hạn 0 · 0 PR mở · 1 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-handoff-1222` | chore-handoff-1222 | — | 0/0 | +0 / −0 | — | — | — |

### Agent đang giữ việc

Không có job nào đang giao/chạy/review/kẹt.

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md) · [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
| Vấn đề, nợ kỹ thuật | [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues), board [Project #5](https://github.com/users/ghism137/projects/5); mã ISS cũ: [docs/issues.md](docs/issues.md) |
| Hướng đi, ngân sách, lộ trình | [docs/plan.md](docs/plan.md) |
| Chuẩn dữ liệu, quy trình nhập | [spec 001](specs/001-data-contract/spec.md) + [contracts](specs/001-data-contract/contracts/) · [spec 002](specs/002-ingestion-v2/spec.md) · danh mục tải: `Data/danh_muc/catalog.csv` (ngoài repo) · giao việc Antigravity: [dispatch-plan](specs/002-ingestion-v2/notes/dispatch-plan.md) |
| Nguyên tắc | [constitution](.specify/memory/constitution.md) (v1.2.0) |
| Job của một mục, ai làm | `specs/NNN-*/tasks.md` trên nhánh mục (link ở bảng "Mục đang mở") |
| Cách làm việc | [jobs](.Agent/rules/jobs.md) · [nhánh, CI](.Agent/rules/branching.md) · [phân vai model](.Agent/rules/model-routing.md) · review PR: [skill review-pr](.Agent/skills/review-pr/SKILL.md) |
| Lịch sử CI, PR | [Actions](https://github.com/ghism137/tro-ly-luat-dan-su/actions) · [PR](https://github.com/ghism137/tro-ly-luat-dan-su/pulls) |

## Chi tiết cho agent

| Thành phần | Trạng thái |
|---|---|
| Feature spec-kit đang chọn | `specs/002-ingestion-v2` (đã merge; T044/T045 còn dở, thẻ ở `.handoff/002-ingestion-v2/cards/` của bản checkout chính) |
| Lịch sử git | `main` gộp thành commit gốc `fbdb887` (22/12); clone cũ: `git fetch && git reset --hard origin/main`. Bảo vệ: ruleset `main-guard` + branch protection; PR của chủ dự án merge bằng `--admin` |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Python | 3.14 mặc định, có 3.12; chưa có venv dự án (#25). Test offline: như CI, `uv run --with-requirements` |
| Node / npm | 22.22 / 10.9; CI chưa kiểm `fe/` (đã build tay OK với vite 8.4.5) |
| Docker / Qdrant | Docker cài, daemon tắt; `docker-compose.yml` ghim Qdrant v1.19.1 (chưa chạy thật); chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Máy dev không có; dùng VM GPU trên GCP (#35) |
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). Chia theo việc: `danh_muc/` (`catalog.csv` 56 văn bản, `members.csv`), `nhap/`, `xu_ly/`, `van_ban/` (trống), `bieu_mau/`. 375 file lao động đợt trước: đã phân loại, chờ áp hiệu lực và duyệt (T044); đề xuất danh mục: `danh_muc/de_xuat/` (T045) |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
