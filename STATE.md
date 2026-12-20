# STATE.md: trạng thái hiện tại (v2)

> Ảnh chụp hiện tại, **ghi đè** cuối mỗi phiên bằng skill `handoff`. Đã làm gì: `docs/handoffs/` (chuỗi có `prev`).
> Vấn đề, nợ, câu hỏi chờ quyết: **GitHub Issues** (board Project #5). `docs/issues.md` chỉ còn bảng đổi mã cũ.
> Không ghi vấn đề vào đây mà không có `#N`.
> Kế hoạch tổng hợp (hướng đi, quyết định, ngân sách, lộ trình): [docs/plan.md](docs/plan.md).

**Cập nhật:** 2026-12-20 · **Handoff mới nhất:** [2026-12-20-05-system-decisions](docs/handoffs/2026-12-20-05-system-decisions.md)

## 1. Vị trí

| Mục | Giá trị |
|---|---|
| Repo | `github.com/ghism137/tro-ly-luat-dan-su` (public). v1 lưu trữ ở remote `v1` |
| Nhánh tích hợp | `main` (chỉ code từ IDE, có branch protection, merge qua PR). Luật: `.Agent/rules/branching.md` |
| Pha | **Viết spec** (spec-kit): 11 spec nháp, chủ dự án đang sửa. Chưa có code v2 |
| Feature spec-kit đang chọn | `specs/001-data-contract` (`.specify/feature.json`) |
| Worktree đang mở | Không |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Constitution | v1.2.0 (`.specify/memory/constitution.md`): riêng tư mức đồ án, model tự host + OpenAI, GCP |

## 2. Đang làm / tiếp theo

Nhóm dữ liệu lao động (#1) **tạm gác**; đang chốt hướng hệ thống (#14).
1. Dựng hạ tầng GCP (#35) và chọn model tự host theo eval (#36).
2. CI chạy test offline cho mọi PR (#40); bộ eval hợp đồng tổng hợp (#39).
3. `/speckit-clarify` cho spec 001–007 để chép các quyết định đã chốt (#16, #19–#23, #37) vào spec.

## 3. Chờ chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #3 | Nguồn metadata thật (ngày ban hành, hiệu lực, link) của 61 văn bản lao động ở đâu? |
| #17 | Lưu file gốc văn bản luật: git, Git LFS hay ngoài repo? |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #35 | Region GCP (đề xuất `asia-southeast1`) và nâng billing để dùng GPU |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? |

## 4. Issue P0 đang mở

Dữ liệu lao động (#1): #3 ngày giả, #4 văn bản mock, #5 thiếu nguồn, #6 trạng thái verified vô nghĩa, #7 thiếu 17/21
trường metadata, #8 văn bản hết hiệu lực không có `valid_to` (tạm gác). Hệ thống: #35 hạ tầng GCP, #36 chiến lược model,
#37 pipeline rà soát, #39 bộ eval, #40 CI, #16 rerank trên GPU, #27 câu ngoài phạm vi không bị từ chối. GitHub: 36 issue
open, 0 quá hạn; board: Project #5 "Trợ lý luật dân sự".

## 5. Môi trường

| Thành phần | Trạng thái |
|---|---|
| Python | 3.14 mặc định, có 3.12; **chưa có venv** (ISS-013) |
| Node / npm | 22.22 / 10.9; `fe/` chưa `npm install` |
| Docker / Qdrant | Docker cài, daemon tắt; chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Máy dev không có; dùng VM GPU trên GCP (#35) |
| Dữ liệu trong repo | Chỉ lao động: `DATA/Lao_Dong`, `DATA/word`, `DATA/legal_forms` (165 file); lĩnh vực khác đã bỏ vì chưa kiểm |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent` |

## 6. Handoff gần nhất

- [2026-12-20-05](docs/handoffs/2026-12-20-05-system-decisions.md): chốt hướng hệ thống: GCP, model tự host + OpenAI, pipeline rà soát
- [2026-12-20-04](docs/handoffs/2026-12-20-04-migrate-issues.md): chuyển toàn bộ sổ issue lên GitHub, đổi thang ưu tiên
- [2026-12-20-03](docs/handoffs/2026-12-20-03-github-issues.md): tên dự án, chuyển sổ issue dữ liệu lên GitHub
- [2026-12-20-02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md): README mới, bỏ dữ liệu chưa kiểm, đo dữ liệu lao động theo file 4
- [2026-12-20-01](docs/handoffs/2026-12-20-01-v2-setup.md): dựng khung v2 (spec-kit, agent, nhánh, handoff, repo mới)
- [2026-11-03-00](docs/handoffs/2026-11-03-00-v1-final-state.md): STATE.md cuối của v1 (gốc chuỗi)
