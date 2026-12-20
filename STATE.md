# STATE.md: trạng thái hiện tại (v2)

> Ảnh chụp hiện tại, **ghi đè** cuối mỗi phiên bằng skill `handoff`. Đã làm gì: `docs/handoffs/` (chuỗi có `prev`).
> Vấn đề, nợ, câu hỏi chờ quyết: `docs/issues.md`. Không ghi vấn đề vào đây mà không có ID.

**Cập nhật:** 2026-12-20 · **Handoff mới nhất:** [2026-12-20-01-v2-setup](docs/handoffs/2026-12-20-01-v2-setup.md)

## 1. Vị trí

| Mục | Giá trị |
|---|---|
| Repo | `github.com/ghism137/AI_Agent_Phap_Ly_v2` (public). v1 lưu trữ ở remote `v1` |
| Nhánh tích hợp | `main` (chỉ code từ IDE, có branch protection, merge qua PR). Luật: `.Agent/rules/branching.md` |
| Pha | **Viết spec** (spec-kit): 11 spec nháp, chủ dự án đang sửa. Chưa có code v2 |
| Feature spec-kit đang chọn | `specs/001-data-contract` (`.specify/feature.json`) |
| Worktree đang mở | Không |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Constitution | v1.1.0 (`.specify/memory/constitution.md`) |

## 2. Đang làm / tiếp theo

1. Chủ dự án sửa spec nháp, bắt đầu từ `specs/001-data-contract/spec.md`.
2. `/speckit-clarify` 001 → 007 (đóng ISS-004…008).
3. `/speckit-plan` spec 001 sau khi có câu trả lời ISS-001.

## 3. Chờ chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| ISS-001 | Nguồn metadata thật (ngày ban hành, hiệu lực, link) của 61 văn bản lao động ở đâu? |
| ISS-004 | Rerank cho bước rà soát: GPU thuê, API, hay bỏ? |
| ISS-012 | Xử lý 606 file đã xóa chưa commit ở repo ngoài |
| ISS-020 | AI Studio đẩy lên GitHub theo cơ chế nào? |

## 4. Issue P1 đang mở

ISS-001, ISS-002 (dữ liệu giả/mock trong release), ISS-004 (tốc độ rerank), ISS-015 (D43 trả lời thay vì từ chối).
Toàn bộ: [docs/issues.md](docs/issues.md) — 20 open, 0 quá hạn.

## 5. Môi trường

| Thành phần | Trạng thái |
|---|---|
| Python | 3.14 mặc định, có 3.12; **chưa có venv** (ISS-013) |
| Node / npm | 22.22 / 10.9; `fe/` chưa `npm install` |
| Docker / Qdrant | Docker cài, daemon tắt; chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Không có (rerank CPU, ISS-004) |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent` |

## 6. Handoff gần nhất

- [2026-12-20-01](docs/handoffs/2026-12-20-01-v2-setup.md): dựng khung v2 (spec-kit, agent, nhánh, handoff, repo mới)
- [2026-11-03-00](docs/handoffs/2026-11-03-00-v1-final-state.md): STATE.md cuối của v1 (gốc chuỗi)
