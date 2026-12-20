# STATE.md: trạng thái hiện tại (v2)

> Ảnh chụp hiện tại, **ghi đè** cuối mỗi phiên bằng skill `handoff`. Đã làm gì: `docs/handoffs/` (chuỗi có `prev`).
> Vấn đề, nợ, câu hỏi chờ quyết: **GitHub Issues** (nơi chính) và các dòng chưa chuyển trong `docs/issues.md`.
> Không ghi vấn đề vào đây mà không có `#N` hoặc `ISS-NNN`.

**Cập nhật:** 2026-12-20 · **Handoff mới nhất:** [2026-12-20-03-github-issues](docs/handoffs/2026-12-20-03-github-issues.md)

## 1. Vị trí

| Mục | Giá trị |
|---|---|
| Repo | `github.com/ghism137/tro-ly-luat-dan-su` (public). v1 lưu trữ ở remote `v1` |
| Nhánh tích hợp | `main` (chỉ code từ IDE, có branch protection, merge qua PR). Luật: `.Agent/rules/branching.md` |
| Pha | **Viết spec** (spec-kit): 11 spec nháp, chủ dự án đang sửa. Chưa có code v2 |
| Feature spec-kit đang chọn | `specs/001-data-contract` (`.specify/feature.json`) |
| Worktree đang mở | Không |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Constitution | v1.1.0 (`.specify/memory/constitution.md`) |

## 2. Đang làm / tiếp theo

1. Thảo luận các sub-issue dữ liệu lao động của #1 trên GitHub (#3–#11), bắt đầu từ #3 và #8.
2. Chuyển ISS-004…020, 027 lên GitHub.
3. Chủ dự án sửa spec nháp, rồi `/speckit-clarify` 001 → 007 (đóng ISS-004…008).

## 3. Chờ chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #3 | Nguồn metadata thật (ngày ban hành, hiệu lực, link) của 61 văn bản lao động ở đâu? |
| ISS-004 | Rerank cho bước rà soát: GPU thuê, API, hay bỏ? |
| ISS-012 | Xử lý 606 file đã xóa chưa commit ở repo ngoài |
| ISS-020 | AI Studio đẩy lên GitHub theo cơ chế nào? |

## 4. Issue P0 đang mở

Dữ liệu lao động (issue cha [#1](https://github.com/ghism137/tro-ly-luat-dan-su/issues/1)): #3 ngày giả, #4 văn bản
mock, #5 thiếu nguồn, #6 trạng thái verified vô nghĩa, #7 thiếu 17/21 trường metadata, #8 văn bản hết hiệu lực không có
`valid_to`. Chưa chuyển: ISS-004 (tốc độ rerank), ISS-015 (D43 trả lời thay vì từ chối). GitHub: 10 open (#1, #3–#11);
`docs/issues.md`: 18 dòng chưa chuyển. 0 quá hạn. Board: Project #5 "Trợ lý luật dân sự" (thang ưu tiên P0/P1/P2).

## 5. Môi trường

| Thành phần | Trạng thái |
|---|---|
| Python | 3.14 mặc định, có 3.12; **chưa có venv** (ISS-013) |
| Node / npm | 22.22 / 10.9; `fe/` chưa `npm install` |
| Docker / Qdrant | Docker cài, daemon tắt; chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Không có (rerank CPU, ISS-004) |
| Dữ liệu trong repo | Chỉ lao động: `DATA/Lao_Dong`, `DATA/word`, `DATA/legal_forms` (165 file); lĩnh vực khác đã bỏ vì chưa kiểm |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent` |

## 6. Handoff gần nhất

- [2026-12-20-03](docs/handoffs/2026-12-20-03-github-issues.md): tên dự án, chuyển sổ issue dữ liệu lên GitHub
- [2026-12-20-02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md): README mới, bỏ dữ liệu chưa kiểm, đo dữ liệu lao động theo file 4
- [2026-12-20-01](docs/handoffs/2026-12-20-01-v2-setup.md): dựng khung v2 (spec-kit, agent, nhánh, handoff, repo mới)
- [2026-11-03-00](docs/handoffs/2026-11-03-00-v1-final-state.md): STATE.md cuối của v1 (gốc chuỗi)
