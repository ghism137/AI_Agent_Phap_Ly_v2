# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-20 · **Handoff mới nhất:** [2026-12-20-06-worktree-jobs](docs/handoffs/2026-12-20-06-worktree-jobs.md)

## Tóm tắt

- **Pha:** viết spec (11 spec nháp, chủ dự án đang sửa). Chưa có code v2. Nhóm dữ liệu lao động (#1) tạm gác.
- **Vừa xong:** công cụ quản lý mục/job/worktree (`wt.py`, `status.py`, hook trailer), CI test offline là cổng vào `main` (#40).
- **Tiếp theo:** dựng hạ tầng GCP (#35) → chọn model theo eval (#36); bộ eval hợp đồng (#39); `/speckit-clarify` spec 001–007.
- **Rủi ro chính:** dữ liệu lao động chưa sạch (#3, #8 phải xong trước Bước 3); chưa có GPU nên rerank còn chậm (#16).

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #35 | Nâng billing tài khoản GCP thứ nhất, xin quota L4 ở `us-central1` |
| #3 | Nguồn metadata thật (ngày ban hành, hiệu lực, link) của 61 văn bản lao động |
| #17 | Lưu file gốc văn bản luật: git, Git LFS hay ngoài repo? |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? |
| — | Vai trò của 3 thành viên (điền vào `docs/plan.md` mục 10 và trường `Owner` trên Project #5) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-20 17:53, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main chưa có · 36 issue mở · P0 mở 15 · chờ quyết 12 · quá hạn 0 · 0 PR mở · 1 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-worktree-mgmt` | chore-worktree-mgmt | — | 0/0 | +0 / −0 | — | — | — |

### Agent đang giữ việc

Không có job nào đang giao/chạy/review/kẹt.

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
| Vấn đề, nợ kỹ thuật | [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues), board [Project #5](https://github.com/users/ghism137/projects/5); mã ISS cũ: [docs/issues.md](docs/issues.md) |
| Hướng đi, ngân sách, lộ trình | [docs/plan.md](docs/plan.md) |
| Nguyên tắc | [constitution](.specify/memory/constitution.md) (v1.2.0) |
| Job của một mục, ai làm | `specs/NNN-*/tasks.md` trên nhánh mục (link ở bảng "Mục đang mở") |
| Cách làm việc | [jobs](.Agent/rules/jobs.md) · [nhánh, CI](.Agent/rules/branching.md) · [phân vai model](.Agent/rules/model-routing.md) |
| Lịch sử CI, PR | [Actions](https://github.com/ghism137/tro-ly-luat-dan-su/actions) · [PR](https://github.com/ghism137/tro-ly-luat-dan-su/pulls) |

## Chi tiết cho agent

| Thành phần | Trạng thái |
|---|---|
| Feature spec-kit đang chọn | `specs/001-data-contract` (`.specify/feature.json`) |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Python | 3.14 mặc định, có 3.12; chưa có venv dự án (#25). Test offline: như CI, `uv run --with-requirements` |
| Node / npm | 22.22 / 10.9; `fe/` chưa `npm install`, CI chưa kiểm `fe/` |
| Docker / Qdrant | Docker cài, daemon tắt; chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Máy dev không có; dùng VM GPU trên GCP (#35) |
| Dữ liệu trong repo | Chỉ lao động: `DATA/Lao_Dong`, `DATA/word`, `DATA/legal_forms` (165 file) |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` |
