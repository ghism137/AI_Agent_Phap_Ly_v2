# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-21 · **Handoff mới nhất:** [2026-12-21-01-manual-intake](docs/handoffs/2026-12-21-01-manual-intake.md)

## Tóm tắt

- **Pha:** viết spec. Chưa có code v2. Dữ liệu: chuẩn mới đã chốt (spec 001, 002), sắp tải tay theo `DATA_v2/catalog.csv`.
- **Vừa xong:** `AGENTS.md` mới (#31); spec 001 có quan hệ cấp Điều + bằng chứng trích nguyên văn + JSON Schema; spec 002 có quy trình B1–B5 sau khi tải tay (Gemini trong Antigravity, không gọi API); file 4 bản 1.1.
- **Tiếp theo:** thay file 4 gốc bằng bản 1.1, giao dòng catalog cho người tải; `/speckit-clarify` spec 001; hạ tầng GCP (#35) → chọn model (#36).
- **Rủi ro chính:** dữ liệu lao động cũ chưa sạch (#3, #8 phải xong trước Bước 3); chưa có GPU nên rerank còn chậm (#16).

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #35 | Nâng billing tài khoản GCP thứ nhất, xin quota L4 ở `us-central1` |
| #3 | Nguồn metadata thật (ngày ban hành, hiệu lực, link) của 61 văn bản lao động |
| #17 | Lưu file gốc văn bản luật: git, Git LFS hay ngoài repo? (tạm thời `DATA_v2/_inbox/` không commit) |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? |
| — | Vai trò của 3 thành viên (điền vào `docs/plan.md` mục 10, `DATA_v2/members.csv` và trường `Owner` trên Project #5) |
| — | Thay file 4 gốc bằng bản `- ban 1.1.docx` trong `../Doc_for_v2/` (file gốc đang mở nên chưa ghi đè được) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-21 12:05, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 34 issue mở · P0 mở 14 · chờ quyết 12 · quá hạn 0 · 0 PR mở · 1 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-handoff-1221` | chore-handoff-1221 | opus (chore) | 0/0 | +0 / −0 | — | — | — |

### Agent đang giữ việc

Không có job nào đang giao/chạy/review/kẹt.

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
| Vấn đề, nợ kỹ thuật | [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues), board [Project #5](https://github.com/users/ghism137/projects/5); mã ISS cũ: [docs/issues.md](docs/issues.md) |
| Hướng đi, ngân sách, lộ trình | [docs/plan.md](docs/plan.md) |
| Chuẩn dữ liệu, quy trình nhập | [spec 001](specs/001-data-contract/spec.md) + [contracts](specs/001-data-contract/contracts/) · [spec 002](specs/002-ingestion-v2/spec.md) · danh mục tải [DATA_v2/catalog.csv](DATA_v2/catalog.csv) |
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
| Dữ liệu trong repo | Cũ: chỉ lao động `DATA/Lao_Dong`, `DATA/word`, `DATA/legal_forms` (165 file). Mới: `DATA_v2/catalog.csv` (56 văn bản, chưa tải), `members.csv`; `_inbox/`, `_work/` bị gitignore |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` |
