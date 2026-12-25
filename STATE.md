# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-25 · **Handoff mới nhất:** [2026-12-25-02-embedding-compare](docs/handoffs/2026-12-25-02-embedding-compare.md)

> Trên nhánh này chỉ khối `parser` và các dòng của phiên `parser` là mới nhất. Phần của phiên khác xem ở nhánh `ide/chore-state-phien` (khi
> nhánh đó vào `main` thì xem ở `main`).

## Tóm tắt

- **Pha:** viết bộ xử lý văn bản của spec 002 trên nhánh `ide/fix-spec-parser-ld`; spec 001, 002 còn Draft, chưa văn bản nào qua đủ B1–B5 (#1).
- **Vừa xong:** bộ đọc docx, PDF, tách cấu trúc và chia chunk chạy đúng trên 8 văn bản lao động; chọn chia theo cấu trúc, ngưỡng 2000 (FR-006).
- **Tiếp theo:** đổi `Status` spec 001, 002, quyết mở PR, làm nốt T012, T033; kiểm chéo CH, án lệ, bản án, giải đáp còn 156 dòng, chờ hạn mức Gemini 28/12.
- **Rủi ro chính:** 23 trong 41 file lao động là scan, phải OCR (#22); cách chia chunk mới đo trên 9 văn bản, 51 câu; một số `status` phải đổi theo ngày từ 05/01/2027 mà chưa có gì tự nhắc (#8).

<!-- phien:parser:begin -->
### Phiên `parser`

**Cập nhật:** 2026-12-25 · **Nhánh:** `ide/fix-spec-parser-ld`, chưa mở PR · **Handoff:** [2026-12-25-02](docs/handoffs/2026-12-25-02-embedding-compare.md)

- **Đang dở:** T012, T033, T058, T059; đo SC-007 chờ có cả kho.
- **Tiếp theo:** làm nốt T012, T033, rồi #96. Chờ chủ dự án đổi `Status` spec 001, 002 và quyết mở PR.

Nhật ký:
- 25/12: so BGE-M3 với Vietnamese_Embedding: model sau tìm tốt hơn ở câu đủ ý, câu ngắn chưa kết luận được; chưa đổi model, so lại khi đo SC-007.
- 25/12: thử 16 câu hỏi ngắn: cách C không hơn A, B về tìm kiếm; giữ C vì ranh giới sạch và chunk ngắn hơn. Mở #95, #96.
- 25/12: chọn chia chunk theo cấu trúc (cách C), ngưỡng 2000; sửa FR-006. Đo trên 51 câu hỏi.
- 25/12: bộ đọc docx, PDF, tách cấu trúc và chia chunk chạy được trên 8 văn bản lao động; 293 test qua, bỏ qua 2.
<!-- phien:parser:end -->

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| Nhánh `ide/fix-spec-parser-ld` | Mở PR vào `main` không? |
| Spec 001, 002 | Đã nói duyệt ngày 25/12, còn đổi dòng `Status` (chỉ chủ dự án làm); có thêm luật "spec chưa Approved thì agent không viết code" không? |
| #16, #19, #20, #23 | Đã quyết 20/12: cho phép chép vào spec 007, 004, 005, 010 rồi đóng issue? |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha thế nào? |
| #32 | Còn dùng AI Studio không? Không thì đóng `not planned` |
| #3, #4, #6, #7, #11, #14, #15, #25, #27–#30, #35–#39, #68 | Quá hạn giữ: đồng ý xử lý theo đề xuất ở handoff 2026-12-24-01 mục 4? |
| #92, #93, #94 | Cấu hình nguồn chính thống; cửa sổ `sap_hieu_luc`; điều kiện gắn nhãn `dung` |
| #87 | Che PII: hệ thống riêng hay nằm trong luồng tài liệu? |
| #88 | Tạo tài khoản GitHub riêng cho agent (chỉ chủ dự án làm được) |
| #10, T044 | Kiểm mẫu rồi cho phép chép 167 file `dung` sang `nhap/quy_pham/` |
| — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-25 12:03, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 34 issue mở · P0 mở 9 · chờ quyết 15 · quá hạn 0 · 0 PR mở · 7 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-handoff-1224` | chore-handoff-1224 | — | 0/0 | +0 / −8 | — | — | — |
| `ide/chore-kiem-danh-muc` | chore-kiem-danh-muc | — | 0/0 | +0 / −9 | — | — | — |
| `ide/chore-state-phien` | chore-state-phien | — | 0/0 | +0 / −0 | — | — | — |
| `ide/chore-tra-so-hieu` | chore-tra-so-hieu | — | 0/0 | +0 / −11 | — | — | — |
| `ide/fix-hieu-luc-sap-toi` | fix-hieu-luc-sap-toi | — | 0/0 | +0 / −8 | — | — | — |
| `ide/fix-nguon-kiem-cheo` | fix-nguon-kiem-cheo | — | 0/0 | +0 / −0 | — | — | — |
| `ide/fix-spec-parser-ld` | fix-spec-parser-ld | — | 1/60 | +37 / −0 | — | — | [002-ingestion-v2](https://github.com/ghism137/tro-ly-luat-dan-su/blob/ide/fix-spec-parser-ld/specs/002-ingestion-v2/tasks.md) |

### Agent đang giữ việc

| Agent | Loại | Job | Trạng thái | Nhánh |
|---|---|---|---|---|
| gemini | search | T044 | review | `ide/fix-spec-parser-ld` |
| opus | code | T010 | review | `ide/fix-spec-parser-ld` |
| opus | code | T012 | chạy | `ide/fix-spec-parser-ld` |
| opus | code | T033 | chạy | `ide/fix-spec-parser-ld` |
| opus | test | T059 | chạy | `ide/fix-spec-parser-ld` |
| opus | think | T058 | chạy | `ide/fix-spec-parser-ld` |
| sonnet | code | T001 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T004 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T006 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T009 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T013 | review | `ide/fix-spec-parser-ld` |

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-25-02](docs/handoffs/2026-12-25-02-embedding-compare.md) · [12-25-01](docs/handoffs/2026-12-25-01-parser-chunk-trial.md) · [12-24-02](docs/handoffs/2026-12-24-02-status-rules-crawl-prep.md) · [12-24-01](docs/handoffs/2026-12-24-01-ld-source-links.md) · [12-23-01](docs/handoffs/2026-12-23-01-official-sources-owner-merge.md) · [12-22-03](docs/handoffs/2026-12-22-03-catalog-crawl-handoff.md) · [12-22-02](docs/handoffs/2026-12-22-02-t045-catalog-review.md) · [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md) · [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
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
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). `danh_muc/`: `catalog.csv` 271 dòng, `an_le.csv` 65, `giai_dap.csv` 15, `ban_an.csv` 24, `members.csv`, `LOG.md`. `nhap/` chia `quy_pham/` (`LD/`, `HN/`, `DD/`, `CH/`), `an_le/`, `giai_dap/`, `ban_an/`, tên file `{id}.*`; đã có 41 file LD tải đợt mới, HN-44 và AL-04-2016. Còn `xu_ly/` (bộ thử parser và chunk ở `xu_ly/thu_nghiem/`), `van_ban/` (trống), `bieu_mau/`. File lao động đợt trước vẫn ở `Data_Raw_n_Processing/` (T044). Chuẩn crawl (file 4, bản 2.5) và danh mục chia sẻ qua Drive; sửa trên máy rồi chạy `Data/dong_bo.py` |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
