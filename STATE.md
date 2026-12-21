# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-21 · **Handoff mới nhất:** [2026-12-21-02-agy-dispatch-data-audit](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md)

## Tóm tắt

- **Pha:** spec 002 đã có plan + tasks (PR #49 chưa merge); dữ liệu ngoài repo, chia theo việc `danh_muc/ nhap/ xu_ly/ van_ban/ bieu_mau/` (#17 đóng).
- **Vừa xong:** điều phối viên tự giao việc cho Gemini trong Antigravity qua `agy` (`.Agent/scripts/dispatch.py`, gate riêng); T044 phân loại 375 file lao động cũ (166 dùng tạm, 208 bỏ) và tra hiệu lực 88 văn bản; T045 xong HN.
- **Tiếp theo:** khi quota Gemini hồi: T045 DD, CH1, CH2, LD; áp hiệu lực + kiểm mẫu T044; trình duyệt danh mục mở rộng; commit hạ tầng `agy` và merge PR #49; rồi bỏ bộ tính toán v1 (#52) và làm lại lịch sử (#51).
- **Rủi ro chính:** quota Gemini (Carbon rất tốn); bằng chứng web chỉ là kết quả tìm kiếm (#21); `main` chưa đọc được `bieu_mau/` tới khi PR #49 merge.

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| — | Duyệt commit các thay đổi chưa commit trên `ide/002-ingestion-v2` (hạ tầng `agy`, notes, tasks, handoff này) |
| #51 | Đã chốt hướng (sau #52: một commit gốc mang tên chủ dự án); cần chủ dự án cho phép tạm tắt branch protection và force push khi tới bước đó |
| #35 | Nâng billing tài khoản GCP thứ nhất, xin quota L4 ở `us-central1` |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? |
| — | Vai trò của 3 thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-21 17:52, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 35 issue mở · P0 mở 14 · chờ quyết 12 · quá hạn 0 · 1 PR mở · 1 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/002-ingestion-v2` | 002-ingestion-v2 | — | 0/45 | +8 / −0 | [#49](https://github.com/ghism137/tro-ly-luat-dan-su/pull/49) | xanh | [002-ingestion-v2](https://github.com/ghism137/tro-ly-luat-dan-su/blob/ide/002-ingestion-v2/specs/002-ingestion-v2/tasks.md) |

### Agent đang giữ việc

| Agent | Loại | Job | Trạng thái | Nhánh |
|---|---|---|---|---|
| gemini | search | T044 | giao | `ide/002-ingestion-v2` |
| gemini | search | T045 | giao | `ide/002-ingestion-v2` |

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
| Vấn đề, nợ kỹ thuật | [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues), board [Project #5](https://github.com/users/ghism137/projects/5); mã ISS cũ: [docs/issues.md](docs/issues.md) |
| Hướng đi, ngân sách, lộ trình | [docs/plan.md](docs/plan.md) |
| Chuẩn dữ liệu, quy trình nhập | [spec 001](specs/001-data-contract/spec.md) + [contracts](specs/001-data-contract/contracts/) · [spec 002](specs/002-ingestion-v2/spec.md) · danh mục tải: `Data/danh_muc/catalog.csv` (ngoài repo) · giao việc Antigravity: [dispatch-plan](specs/002-ingestion-v2/notes/dispatch-plan.md) |
| Nguyên tắc | [constitution](.specify/memory/constitution.md) (v1.2.0) |
| Job của một mục, ai làm | `specs/NNN-*/tasks.md` trên nhánh mục (link ở bảng "Mục đang mở") |
| Cách làm việc | [jobs](.Agent/rules/jobs.md) · [nhánh, CI](.Agent/rules/branching.md) · [phân vai model](.Agent/rules/model-routing.md) |
| Lịch sử CI, PR | [Actions](https://github.com/ghism137/tro-ly-luat-dan-su/actions) · [PR](https://github.com/ghism137/tro-ly-luat-dan-su/pulls) |

## Chi tiết cho agent

| Thành phần | Trạng thái |
|---|---|
| Feature spec-kit đang chọn | `specs/002-ingestion-v2` (`.specify/feature.json` trong worktree `002-ingestion-v2`) |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Python | 3.14 mặc định, có 3.12; chưa có venv dự án (#25). Test offline: như CI, `uv run --with-requirements` |
| Node / npm | 22.22 / 10.9; `fe/` chưa `npm install`, CI chưa kiểm `fe/` |
| Docker / Qdrant | Docker cài, daemon tắt; chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Máy dev không có; dùng VM GPU trên GCP (#35) |
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). Chia theo việc: `danh_muc/` (`catalog.csv` 56 văn bản, `members.csv`), `nhap/`, `xu_ly/`, `van_ban/` (trống), `bieu_mau/`. 375 file lao động đợt trước: đã phân loại, chờ áp hiệu lực và duyệt (T044); đề xuất danh mục: `danh_muc/de_xuat/` (T045) |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` |
