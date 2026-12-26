# STATE: trạng thái hiện tại

> Nhiều phiên chạy song song, mỗi phiên một vai trò. File này có phần **chung** và **một khối riêng cho mỗi phiên**.
>
> 1. **Đầu phiên:** tìm khối ứng với vai trò được giao. Việc dở dang, nhật ký, handoff của mình chỉ lấy từ khối đó.
>    Khối khác là việc của phiên khác: đọc để biết, không làm tiếp, không nhận là của mình.
> 2. **Khi ghi:** chỉ sửa khối của mình và các dòng mang mã phiên mình ở "Cần chủ dự án quyết". Không sửa, không xóa khối khác.
> 3. **Chưa rõ vai trò, hoặc chưa có khối:** hỏi chủ dự án, rồi thêm khối mới theo mẫu ở skill `handoff` bước 4.
> 4. **Bản nào mới nhất:** khối của mình ở worktree của mình; khối của phiên khác ở `git show origin/main:STATE.md`
>    (chạy `git fetch` trước) hoặc trên nhánh ghi trong khối đó.

## Tình hình chung

- **Pha:** chuẩn bị dữ liệu và viết bộ xử lý cho spec 002; spec 001, 002 còn Draft, chưa văn bản nào qua đủ B1–B5 (#1).
- **Rủi ro chính:** 23 trong 43 file lao động là scan, phải OCR (#22); một số `status` phải đổi theo ngày từ 05/01/2027 mà chưa có gì tự
  nhắc.

## Các phiên

| Mã phiên | Vai trò | Được ghi | Không làm |
|---|---|---|---|
| `crawl` | Tìm nguồn, tải văn bản, giữ danh mục | `Data/danh_muc/`, `Data/nhap/`, `Data/xu_ly/kiem_cheo/`, file 4 trên Drive | Code parser, chunking; dòng HN, DD của người khác |
| `parser` | Bộ đọc file, tách cấu trúc, chia chunk (spec 002) | Nhánh `ide/fix-spec-parser-ld`, `Data/xu_ly/thu_nghiem/` | Sửa `Data/nhap/`; sửa danh mục khi chủ dự án chưa đồng ý |
| `kien-truc` | Bàn kiến trúc, spec; soạn đề xuất cho chủ dự án | Chỉ sửa spec khi chủ dự án yêu cầu | Code, crawl |
| `kiem-pr` | Review PR, commit, nhánh; soạn issue khi được phép | Không ghi vào repo | Sửa code, merge |

<!-- phien:crawl:begin -->
### Phiên `crawl`

**Cập nhật:** 2026-12-25 · **Nhánh:** `ide/chore-state-phien`, `ide/fix-nguon-kiem-cheo` · **Handoff:** [2026-12-24-03](docs/handoffs/2026-12-24-03-parser-trial-prep.md)

- **Đang dở:** kiểm chéo CH, án lệ, bản án, giải đáp. Sonnet xong; Gemini còn 156 dòng, chờ hạn mức làm mới 28/12 và lệnh của chủ dự án.
- **Tiếp theo:** ghi quyết định của chủ dự án về 42 mục xung đột vào danh mục; 7 dòng LD còn phải tải tay (LD-02, 27, 33, 36, 38, 44, 118).
- **Chờ người khác:** người phụ trách HN, DD kiểm danh mục mảng mình rồi tải theo file 4; số hiệu HN, DD chưa kiểm xong.

Nhật ký:
- 25/12: làm #92, #94 (PR #99): danh sách nguồn dùng chung, siết nhãn `dung`, đổi link chuyển hướng ra địa chỉ thật.
- 25/12: thêm LD-30b, LD-73b (#85); đóng #3, #4, #6, #7, #8, #18, #30, #85, #86; mở #97 (xử lý thời gian), #98 (sửa spec truy xuất).
- 25/12: chia `STATE.md` theo phiên.
- 24/12: tải 39 trong 46 văn bản lao động vào `Data/nhap/`; file 4 lên bản 2.5; PR #89, #90, #91 đã vào `main`.
- 24/12: kiểm số hiệu 129 dòng lao động, không thấy số sai; chốt quy tắc máy kết luận hiệu lực (spec 001, 002).
<!-- phien:crawl:end -->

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

<!-- phien:kien-truc:begin -->
### Phiên `kien-truc`

**Cập nhật:** 2026-12-26 · **Nhánh:** `ide/fix-spec-parser-ld` · **Handoff:** [2026-12-26-01](docs/handoffs/2026-12-26-01-spec-review-contract-templates.md)

- **Đang dở:** không có việc đang giữ. PR của nhánh chờ chủ dự án xem.
- **Tiếp theo:** chờ chủ dự án chốt #97, #95 (spec 012 mục "Chưa quyết"), rồi sửa spec 012.

Nhật ký:
- 26/12: ghép `main` vào `ide/fix-spec-parser-ld`; mở #105, #106, #107 cho code biểu mẫu lệch spec 011.
- 26/12: tách phần truy xuất của spec 002 thành spec 012, giữ nguyên số FR và task.
- 26/12: constitution 1.3.0 và spec 011: cho dùng mẫu hợp đồng tham khảo của bên thứ ba, luôn cảnh báo, code chặn không cho LLM nhận.
- 26/12: rà và sửa spec 001, 002, 003, 004, 007, 009; ghi quyết định của #98 và #93 vào spec.
- 25/12: mở nhánh `ide/fix-spec-parser-ld`, soạn lời giao việc cho phiên `parser`.
<!-- phien:kien-truc:end -->

<!-- phien:kiem-pr:begin -->
### Phiên `kiem-pr`

**Cập nhật:** 2026-12-24 · **Nhánh:** không có · **Handoff:** chưa có

- **Đang dở:** không có PR nào chờ review.
- **Tiếp theo:** review PR của `ide/fix-spec-parser-ld` khi được mở.

Nhật ký:
- 24/12: review ba PR đang mở; tạo issue #92, #93, #94 từ kết quả review.
<!-- phien:kiem-pr:end -->

## Cần chủ dự án quyết

| Phiên | Issue | Câu hỏi |
|---|---|---|
| `crawl` | — | Quyết 42 mục trong `Data/xu_ly/danh_sach_xung_dot.html` |
| `crawl` | #10, T044 | Kiểm mẫu rồi cho phép chép 167 file `dung` sang `nhap/quy_pham/` |
| `parser` | — | Mở PR cho nhánh `ide/fix-spec-parser-ld` không? |
| `kien-truc` | — | Xem và merge PR của `ide/fix-spec-parser-ld` (chỉ chủ dự án merge) |
| `kien-truc` | Spec 001, 002, 011, 012 | Đọc và đổi dòng `Status` nếu duyệt; 001, 002 có sửa thêm sau lần nói duyệt 25/12. Có thêm luật "spec chưa Approved thì agent không viết code" không? |
| `kien-truc` | #105–#107 | Sửa code biểu mẫu ngay, hay để tới khi bật `FORMS_ENABLED` hoặc bắt đầu spec 011? |
| `kien-truc` | #16, #19, #20, #23 | Đã quyết 20/12: cho phép chép vào spec 007, 004, 005, 010 rồi đóng issue? |
| `kien-truc` | #97, #95 | Lấy mốc thời gian từ câu hỏi thế nào; xử lý thông tư, nghị định đứng trước luật ra sao |
| `kien-truc` | #87 | Che PII: hệ thống riêng hay nằm trong luồng tài liệu? |
| chung | #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha thế nào? |
| chung | #32 | Còn dùng AI Studio không? Không thì đóng `not planned` |
| chung | #11, #14, #15, #25, #27–#29, #35–#39, #68 | Quá hạn giữ: đồng ý xử lý theo đề xuất ở handoff 2026-12-24-01 mục 4? |
| chung | #88 | Tạo tài khoản GitHub riêng cho agent (chỉ chủ dự án làm được) |
| chung | — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-26 23:45, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 39 issue mở · P0 mở 9 · chờ quyết 16 · quá hạn 0 · 1 PR mở · 8 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-handoff-1224` | chore-handoff-1224 | — | 0/0 | +0 / −15 | — | — | — |
| `ide/chore-handoff-1225` | chore-handoff-1225 | — | 0/0 | +1 / −0 | [#104](https://github.com/ghism137/tro-ly-luat-dan-su/pull/104) | xanh | — |
| `ide/chore-kiem-danh-muc` | chore-kiem-danh-muc | — | 0/0 | +0 / −16 | — | — | — |
| `ide/chore-state-phien` | chore-state-phien | — | 0/0 | +0 / −5 | — | — | — |
| `ide/chore-tra-so-hieu` | chore-tra-so-hieu | — | 0/0 | +0 / −18 | — | — | — |
| `ide/fix-hieu-luc-sap-toi` | fix-hieu-luc-sap-toi | — | 0/0 | +0 / −15 | — | — | — |
| `ide/fix-nguon-kiem-cheo` | fix-nguon-kiem-cheo | — | 0/0 | +0 / −4 | — | — | — |
| `ide/fix-spec-parser-ld` | fix-spec-parser-ld | — | 1/63 | +79 / −0 | — | — | [002-ingestion-v2](https://github.com/ghism137/tro-ly-luat-dan-su/blob/ide/fix-spec-parser-ld/specs/002-ingestion-v2/tasks.md), [012-retrieval-v2](https://github.com/ghism137/tro-ly-luat-dan-su/blob/ide/fix-spec-parser-ld/specs/012-retrieval-v2/tasks.md) |

### Agent đang giữ việc

| Agent | Loại | Job | Trạng thái | Nhánh |
|---|---|---|---|---|
| gemini | search | T044 | review | `ide/fix-spec-parser-ld` |
| opus | code | T010 | review | `ide/fix-spec-parser-ld` |
| opus | code | T012 | review | `ide/fix-spec-parser-ld` |
| opus | test | T059 | chạy | `ide/fix-spec-parser-ld` |
| opus | think | T058 | chạy | `ide/fix-spec-parser-ld` |
| sonnet | code | T001 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T004 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T006 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T007 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T009 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T011 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T013 | review | `ide/fix-spec-parser-ld` |
| sonnet | code | T033 | review | `ide/fix-spec-parser-ld` |

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff mới nhất của từng phiên: xem khối phiên. Trước khi chia phiên: [12-24-02](docs/handoffs/2026-12-24-02-status-rules-crawl-prep.md) · [12-24-01](docs/handoffs/2026-12-24-01-ld-source-links.md) · [12-23-01](docs/handoffs/2026-12-23-01-official-sources-owner-merge.md) · [12-22-03](docs/handoffs/2026-12-22-03-catalog-crawl-handoff.md) · [12-22-02](docs/handoffs/2026-12-22-02-t045-catalog-review.md) · [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md) · [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
| Vấn đề, nợ kỹ thuật | [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues), board [Project #5](https://github.com/users/ghism137/projects/5); mã ISS cũ: [docs/issues.md](docs/issues.md) |
| Hướng đi, ngân sách, lộ trình | [docs/plan.md](docs/plan.md) |
| Chuẩn dữ liệu, quy trình nhập | [spec 001](specs/001-data-contract/spec.md) + [contracts](specs/001-data-contract/contracts/) · [spec 002](specs/002-ingestion-v2/spec.md) · truy xuất: [spec 012](specs/012-retrieval-v2/spec.md) · danh mục tải: `Data/danh_muc/catalog.csv` + nhật ký `Data/danh_muc/LOG.md` (ngoài repo; bản chia sẻ trên Drive dùng chung) · giao việc Antigravity: [dispatch-plan](specs/002-ingestion-v2/notes/dispatch-plan.md) |
| Nguyên tắc | [constitution](.specify/memory/constitution.md) (v1.3.0) |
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
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). `danh_muc/`: `catalog.csv` 273 dòng, `an_le.csv` 65, `giai_dap.csv` 15, `ban_an.csv` 24, `members.csv`, `LOG.md`. `nhap/` chia `quy_pham/` (`LD/`, `HN/`, `DD/`, `CH/`), `an_le/`, `giai_dap/`, `ban_an/`, tên file `{id}.*`; đã có 43 file LD tải đợt mới, HN-44 và AL-04-2016. Còn `xu_ly/` (bộ thử parser và chunk ở `xu_ly/thu_nghiem/`), `van_ban/` (trống), `bieu_mau/`. File lao động đợt trước vẫn ở `Data_Raw_n_Processing/` (T044). Chuẩn crawl (file 4, bản 2.5) và danh mục chia sẻ qua Drive; sửa trên máy rồi chạy `Data/dong_bo.py` |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
