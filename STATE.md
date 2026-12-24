# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-23 · **Handoff mới nhất:** [2026-12-22-03-catalog-crawl-handoff](docs/handoffs/2026-12-22-03-catalog-crawl-handoff.md)

## Tóm tắt

- **Pha:** spec 002 (nhập liệu) đã vào `main`; danh mục văn bản đã dựng xong, chuẩn bị giao người tải bên ngoài trước khi nhập lại B1–B5.
- **Vừa xong:** sửa 8 điểm review của PR #74 (nhánh `ide/002-spec-review-fixes`): mã `GD-`/`BA-` trong schema B1–B5, `text_source = ocr`, hậu tố mảnh `~{n}` của `chunk_id`, max thắng min khi chia chunk, B3 đề xuất `yeu_to_quyet_dinh`. Trước đó (PR #74, đã vào `main` 23/12): sửa spec 001 và 002 theo quyết định 22/12: chia chunk theo ngữ nghĩa cho Điều dài (FR-006, R17), locator thêm `d12dd`, khoảng `d36k2-k4` và vị trí án lệ `al-…`; án lệ là loại tài liệu riêng (spec 001 FR-022 đến FR-025, `precedent.schema.json`; spec 002 User Story 5, data-model §10, T046–T051); `.doc` giữ R4; tên đương sự giữ như bản công bố. Thêm giải đáp vướng mắc (FR-026, `guidance.schema.json`) và bản án công bố (FR-027, `court-decision.schema.json` dùng chung với nguồn án lệ), bảng mã tiền tố LD/HN/DD/CH, AL, GD, BA (FR-028), T052–T055. Dữ liệu: `an_le.csv` 65 dòng (toàn bộ án lệ dân sự và 2 án lệ hành chính về đất đai), `giai_dap.csv` 15 dòng (đủ link, đa số PDF scan), `ban_an.csv` 24 dòng (chờ mở trang kiểm), `nhap/` chia theo nhóm, kiểm lớp chữ PDF bằng `be/intake/file_kind.py`, `catalog.csv` còn 247 dòng, file 4 lên 2.0 (mục 13 án lệ, mục 14 giải đáp, bản án, bảng mã), file 2, 3 và Drive đã đồng bộ. Trước đó: review parser v1 ([tổng hợp](specs/002-ingestion-v2/notes/parser-v1-review.md)), 29 ca lỗi v1 thành test mặc định cho v2.
- **Tiếp theo:** chủ dự án duyệt PR sửa 8 điểm review; mở kiểm link kho cũ (5 link `vbpl.vn` gắn cờ "KIỂM LINK"); kiểm mẫu rồi chép file `dung` sang `nhap/quy_pham/` (T044); chọn cách OCR cho giải đáp scan (spec 009), chủ dự án đối chiếu từng từ; gửi file 4 + `catalog.csv`, `an_le.csv`, `giai_dap.csv`, `ban_an.csv` cho người tải theo lĩnh vực, P0 trước. Trong 1–2 tuần chờ tải: làm bộ đọc và tách cấu trúc mới (T009–T012, T033) theo spec đã sửa, và mở rộng agent LangGraph theo [đánh giá LangGraph](specs/notes/langgraph-v2-eval.md).
- **Đang chờ:** dựng GCP và chạy thử model tự host (Qwen sinh text, Qwen-VL đọc ảnh) để sau, chủ dự án quyết 22/12 (#35).
- **Rủi ro chính:** `status` điền sẵn và kết quả tra mục 11 chưa đối chiếu nguồn bậc 1, 133 dòng còn cờ xác minh (#21); file lao động cũ chưa có trang nguồn nên B1 sẽ dừng (#5, #10); gói Python lớn chưa nâng (#68); **`cleaner.py` và `loader.py` không có test nào** (test hiện có chỉ 3 ca parser và cache vector): bộ đọc, bộ làm sạch v2 phải có test offline từ đầu.

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #10, T044 | Kho cũ đã chốt (22/12): 167 file `dung` (giữ cả 27 văn bản hết hiệu lực), 5 văn bản thêm vào catalog (LD-21b, LD-105–108), 33 link kho cũ đã điền (`.gov.vn` và `chinhphu.vn` là hợp lệ; 5 link `vbpl.vn` gắn cờ "KIỂM LINK"). Còn: kiểm mẫu, chép file `dung` sang `nhap/quy_pham/`; xóa `bo` và `Data_Raw_n_Processing/` sau khi B1 chạy đúng |
| #35 | Đang chờ (quyết 22/12): dựng GCP để sau. Khi mở lại: nâng billing tài khoản thứ nhất, bật cảnh báo ngân sách, xin quota L4 ở `us-central1`, rồi chạy thử ngắn (vLLM + Qwen ~14B 4-bit; Qwen-VL ~7B đo CER trên vài ảnh scan; hai model chạy lần lượt trên một L4) và tắt máy |
| T009–T012 | Đã quyết 22/12, đã sửa spec (PR #74). Quyết 23/12: lấy AL-89-2026, AL-90-2026 (án lệ hành chính về đất đai); sau khi tải, model nhẹ kiểm dạng file (FR-025, T056); giải đáp scan OCR rồi đối chiếu từng từ; công văn đơn lẻ tạm bỏ qua |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? (nhánh `ais/*` phải tách từ `main` mới sau 22/12) |
| — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5); hiện chỉ tài khoản `tupeueong` cộng tác (quyền Write) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-22 15:18, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 31 issue mở · P0 mở 14 · chờ quyết 10 · quá hạn 0 · 0 PR mở · 1 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-eval-parser-graph` | chore-eval-parser-graph | — | 1/45 | +2 / −0 | — | — | [002-ingestion-v2](https://github.com/ghism137/tro-ly-luat-dan-su/blob/ide/chore-eval-parser-graph/specs/002-ingestion-v2/tasks.md) |

### Agent đang giữ việc

| Agent | Loại | Job | Trạng thái | Nhánh |
|---|---|---|---|---|
| gemini | search | T044 | review | `ide/chore-eval-parser-graph` |

### Cảnh báo

Không có.
<!-- status:end -->

## Đi sâu

| Muốn biết | Đọc |
|---|---|
| Đã làm gì, vì sao, theo thứ tự | Handoff: [12-22-03](docs/handoffs/2026-12-22-03-catalog-crawl-handoff.md) · [12-22-02](docs/handoffs/2026-12-22-02-t045-catalog-review.md) · [12-22-01](docs/handoffs/2026-12-22-01-repo-guard-history.md) · [12-21-02](docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md) · [12-21-01](docs/handoffs/2026-12-21-01-manual-intake.md) · [06](docs/handoffs/2026-12-20-06-worktree-jobs.md) · [05](docs/handoffs/2026-12-20-05-system-decisions.md) · [04](docs/handoffs/2026-12-20-04-migrate-issues.md) · [03](docs/handoffs/2026-12-20-03-github-issues.md) · [02](docs/handoffs/2026-12-20-02-fresh-identity-data-audit.md) · [toàn bộ chuỗi](docs/handoffs/) |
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
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). Chia theo việc: `danh_muc/` (`catalog.csv` 267 dòng, cột `viec_can_lam`, `status`; `LOG.md`; `members.csv`; bảng duyệt T045 ở `de_xuat/`), `nhap/` (DD-43, HN-44), `xu_ly/`, `van_ban/` (trống), `bieu_mau/`. File lao động đợt trước: phân loại xong (T044), vẫn ở `Data_Raw_n_Processing/`, chờ duyệt chuyển. Chuẩn crawl (file 4) và catalog chia sẻ cho người tải qua Drive, không qua GitHub |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
