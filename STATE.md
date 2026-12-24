# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-24 · **Handoff mới nhất:** [2026-12-24-01-ld-source-links](docs/handoffs/2026-12-24-01-ld-source-links.md)

## Tóm tắt

- **Pha:** chuẩn bị dữ liệu cho spec 002; spec 001, 002 còn Draft, chưa văn bản nào qua B1–B5 (#1).
- **Vừa xong:** danh mục có 268 dòng, 110/126 dòng lao động có link nguồn (#5, #9); PR #89 (nhãn hiệu lực khi truy xuất) và #90 (bộ kiểm chéo danh mục) chờ duyệt.
- **Tiếp theo:** tra tiếp 113 số hiệu lao động bằng Gemini khi có lệnh và hạn mức; chủ dự án tải 5–10 file đầu để kiểm dạng file và chọn công cụ OCR (#22).
- **Rủi ro chính:** phần lớn link và `status` mới kiểm qua tìm kiếm (#8), một số `status` phải đổi theo ngày từ 05/01/2027 mà chưa có gì tự nhắc, và 25 issue đã quá hạn giữ.

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| PR #89, #90 | Duyệt và merge? |
| — | Sửa số đã cũ ở CH-70, HN-22, DD-26 và thêm 3 văn bản lao động (Luật 57/2026/QH16, NĐ 235/2026, TT 09/2026) vào danh mục? |
| Spec 001, 002 | Đọc và duyệt (spec 002 đọc sau khi merge #89); có thêm luật "spec chưa Approved thì agent không viết code" không? |
| #16, #19, #20, #23 | Đã quyết 20/12: cho phép chép vào spec 007, 004, 005, 010 rồi đóng issue? |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha thế nào? |
| #32 | Còn dùng AI Studio không? Không thì đóng `not planned` |
| #3, #4, #6, #7, #11, #14, #15, #25, #27–#30, #35–#39, #68 | Quá hạn giữ: đồng ý xử lý theo đề xuất ở handoff 2026-12-24-01 mục 4? |
| #87 | Che PII: hệ thống riêng hay nằm trong luồng tài liệu? |
| #88 | Tạo tài khoản GitHub riêng cho agent (chỉ chủ dự án làm được) |
| #10, T044 | Kiểm mẫu rồi cho phép chép 167 file `dung` sang `nhap/quy_pham/` |
| — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-24 17:48, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 36 issue mở · P0 mở 14 · chờ quyết 11 · quá hạn 0 · 2 PR mở · 10 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/002-optional-snapshot` | 002-optional-snapshot | — | 0/0 | +0 / −10 | — | — | — |
| `ide/002-remove-coderabbit` | 002-remove-coderabbit | — | 0/0 | +0 / −13 | — | — | — |
| `ide/009-ocr-decision` | 009-ocr-decision | — | 0/0 | +0 / −15 | — | — | — |
| `ide/chore-handoff-1223` | chore-handoff-1223 | — | 0/0 | +0 / −5 | — | — | — |
| `ide/chore-handoff-1224` | chore-handoff-1224 | — | 0/0 | +0 / −0 | — | — | — |
| `ide/chore-kiem-danh-muc` | chore-kiem-danh-muc | — | 0/0 | +1 / −0 | [#90](https://github.com/ghism137/tro-ly-luat-dan-su/pull/90) | xanh | — |
| `ide/chore-ld-links` | chore-ld-links | — | 0/0 | +0 / −6 | — | — | — |
| `ide/chore-owner-merge` | chore-owner-merge | — | 0/0 | +0 / −7 | — | — | — |
| `ide/fix-hieu-luc-sap-toi` | fix-hieu-luc-sap-toi | — | 1/56 | +1 / −0 | [#89](https://github.com/ghism137/tro-ly-luat-dan-su/pull/89) | xanh | [002-ingestion-v2](https://github.com/ghism137/tro-ly-luat-dan-su/blob/ide/fix-hieu-luc-sap-toi/specs/002-ingestion-v2/tasks.md) |
| `ide/fix-intake-provenance` | fix-intake-provenance | — | 0/0 | +0 / −5 | — | — | — |

### Agent đang giữ việc

| Agent | Loại | Job | Trạng thái | Nhánh |
|---|---|---|---|---|
| gemini | search | T044 | review | `ide/fix-hieu-luc-sap-toi` |

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-24-01](docs/handoffs/2026-12-24-01-ld-source-links.md) · [12-23-01](docs/handoffs/2026-12-23-01-official-sources-owner-merge.md) · [12-22-03](docs/handoffs/2026-12-22-03-catalog-crawl-handoff.md) · [12-22-02](docs/handoffs/2026-12-22-02-t045-catalog-review.md) · [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md) · [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
| Vấn đề, nợ kỹ thuật | [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues), board [Project #5](https://github.com/users/ghism137/projects/5); mã ISS cũ: [docs/issues.md](docs/issues.md) |
| Hướng đi, ngân sách, lộ trình | [docs/plan.md](docs/plan.md) |
| Chuẩn dữ liệu, quy trình nhập | [spec 001](specs/001-data-contract/spec.md) + [contracts](specs/001-data-contract/contracts/) · [spec 002](specs/002-ingestion-v2/spec.md) · danh mục tải: `Data/danh_muc/catalog.csv` + nhật ký `Data/danh_muc/LOG.md` (ngoài repo; bản chia sẻ trên Drive dùng chung) · giao việc Antigravity: [dispatch-plan](specs/002-ingestion-v2/notes/dispatch-plan.md) |
| Nguyên tắc | [constitution](.specify/memory/constitution.md) (v1.2.0) |
| Job của một mục, ai làm | `specs/NNN-*/tasks.md` trên nhánh mục (link ở bảng "Mục đang mở") |
| Cách làm việc | [jobs](.Agent/rules/jobs.md) · [nhánh, CI](.Agent/rules/branching.md) · [phân vai model](.Agent/rules/model-routing.md) · review PR: [skill review-pr](.Agent/skills/review-pr/SKILL.md) |
| Lịch sử CI, PR | [Actions](https://github.com/ghism137/tro-ly-luat-dan-su/actions) · [PR](https://github.com/ghism137/tro-ly-luat-dan-su/pulls) |

## Chi tiết cho agent

| Thành phần | Trạng thái |
|---|---|
| Feature spec-kit đang chọn | `specs/002-ingestion-v2` (đã merge; T045 xong, T044 còn bước chuyển file, thẻ ở `.handoff/002-ingestion-v2/cards/` của bản checkout chính) |
| Lịch sử git | `main` gộp thành commit gốc `fbdb887` (22/12); clone cũ: `git fetch && git reset --hard origin/main`. Bảo vệ: ruleset `main-guard` + branch protection; chỉ chủ dự án merge (tự tích ô bypass hoặc tự chạy `--admin`), agent không merge |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Python | 3.14 mặc định, có 3.12; chưa có venv dự án (#25). Test offline: như CI, `uv run --with-requirements` |
| Node / npm | 22.22 / 10.9; CI chưa kiểm `fe/` (đã build tay OK với vite 8.4.5) |
| Docker / Qdrant | Docker cài, daemon tắt; `docker-compose.yml` ghim Qdrant v1.19.1 (chưa chạy thật); chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Máy dev không có; dùng VM GPU trên GCP (#35) |
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). `danh_muc/`: `catalog.csv` 268 dòng, `an_le.csv` 65, `giai_dap.csv` 15, `ban_an.csv` 24, `members.csv`, `LOG.md`. `nhap/` chia `quy_pham/`, `an_le/`, `giai_dap/`, `ban_an/`, tên file `{id}.*`; mới có HN-44 và AL-04-2016. Còn `xu_ly/`, `van_ban/` (trống), `bieu_mau/`. File lao động đợt trước vẫn ở `Data_Raw_n_Processing/` (T044). Chuẩn crawl (file 4, bản 2.3) và danh mục chia sẻ qua Drive; sửa trên máy rồi chạy `Data/dong_bo.py` |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
