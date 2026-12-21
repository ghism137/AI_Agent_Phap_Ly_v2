# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-22 · **Handoff mới nhất:** [2026-12-22-02-t045-catalog-review](docs/handoffs/2026-12-22-02-t045-catalog-review.md)

## Tóm tắt

- **Pha:** spec 002 (nhập liệu) đã vào `main`; đang dựng lại danh mục văn bản trước khi nhập lại B1–B5. Cổng kiểm repo và lịch sử `main` một commit gốc xong ở [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md).
- **Vừa xong:** T045 tra xong 5 phạm vi bằng Gemini Hydrogen-medium (157 đề xuất), gộp thành bảng duyệt `Data/danh_muc/de_xuat/bang_duyet_T045.xlsx` (141 văn bản mới, 27 sửa dòng, 9 chưa xác minh) (#1, #9).
- **Tiếp theo:** chủ dự án duyệt bảng → cập nhật `catalog.csv` + file 4; T044 áp hiệu lực cho 375 file cũ; nhập lại P0 theo B1–B5.
- **Rủi ro chính:** bằng chứng hiệu lực chỉ là kết quả tìm kiếm, link tạm hết hạn (#21); dữ liệu lao động cũ chưa sạch (#1, #3–#10); gói Python lớn chưa nâng (#68).

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #1, #9 | Duyệt bảng `Data/danh_muc/de_xuat/bang_duyet_T045.xlsx` (cột Quyết định ở sheet Văn bản mới, Sửa dòng catalog, Chưa xác minh) |
| — | Duyệt danh sách dùng/bỏ 375 file lao động cũ sau khi áp hiệu lực (T044), trước khi xóa `Data_Raw_n_Processing/` |
| #35 | Nâng billing tài khoản GCP thứ nhất, xin quota L4 ở `us-central1` |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? (nhánh `ais/*` phải tách từ `main` mới sau 22/12) |
| — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5); hiện chỉ tài khoản `tupeueong` cộng tác (quyền Write) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-22 00:53, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 32 issue mở · P0 mở 14 · chờ quyết 11 · quá hạn 0 · 0 PR mở · 3 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/agy-t045` | agy-t045 | — | 0/0 | +0 / −0 | — | — | — |
| `ide/agy-t045-ch2` | agy-t045-ch2 | — | 0/0 | +0 / −0 | — | — | — |
| `ide/chore-handoff-1222b` | chore-handoff-1222b | — | 0/0 | +0 / −0 | — | — | — |

### Agent đang giữ việc

Không có job nào đang giao/chạy/review/kẹt.

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-22-02](docs/handoffs/2026-12-22-02-t045-catalog-review.md) · [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md) · [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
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
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). Chia theo việc: `danh_muc/` (`catalog.csv` 56 văn bản, `members.csv`; đề xuất T045 + bảng duyệt ở `de_xuat/`), `nhap/`, `xu_ly/`, `van_ban/` (trống), `bieu_mau/`. 375 file lao động đợt trước: đã phân loại, chờ áp hiệu lực và duyệt (T044); T045 tra xong, bảng duyệt chờ chủ dự án |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
