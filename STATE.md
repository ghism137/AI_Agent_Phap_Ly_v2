# STATE: trạng thái hiện tại

> Phần đầu (tới hết "Số liệu kỹ thuật") đọc trong một màn hình là đủ biết tình hình. Chi tiết: theo link ở "Đi sâu".
> Ghi đè cuối mỗi phiên bằng skill `handoff`; khối số liệu do `python .Agent/scripts/status.py --write` sinh, không sửa tay.

**Cập nhật:** 2026-12-22 · **Handoff mới nhất:** [2026-12-22-03-catalog-crawl-handoff](docs/handoffs/2026-12-22-03-catalog-crawl-handoff.md)

## Tóm tắt

- **Pha:** spec 002 (nhập liệu) đã vào `main`; danh mục văn bản đã dựng xong, chuẩn bị giao người tải bên ngoài trước khi nhập lại B1–B5.
- **Vừa xong:** T045 duyệt xong; `catalog.csv` 267 dòng có cột `viec_can_lam` (cần tải 186, chỉ điền link 72) và `status`; chuẩn crawl (file 4) bản 1.6 đã lên Drive dùng chung (#1, #5, #8, #9).
- **Tiếp theo:** chủ dự án mở kiểm 33 link kho cũ trong catalog (cờ "KIỂM LINK"); kiểm mẫu rồi chép file `dung` sang `nhap/{id}/` (T044); gửi file 4 + catalog cho người tải theo lĩnh vực, P0 trước; nhập lại P0 theo B1–B5. Trong 1–2 tuần chờ tải: làm bộ đọc và tách cấu trúc mới (T009–T012) theo [đánh giá parser v1](specs/002-ingestion-v2/notes/parser-v1-eval.md), và mở rộng agent LangGraph cho quy trình mới theo [đánh giá LangGraph](specs/notes/langgraph-v2-eval.md).
- **Đang chờ:** dựng GCP và chạy thử model tự host (Qwen sinh text, Qwen-VL đọc ảnh) để sau, chủ dự án quyết 22/12 (#35).
- **Rủi ro chính:** `status` điền sẵn và kết quả tra mục 11 chưa đối chiếu nguồn bậc 1, 133 dòng còn cờ xác minh (#21); file lao động cũ chưa có trang nguồn nên B1 sẽ dừng (#5, #10); gói Python lớn chưa nâng (#68).

## Cần chủ dự án quyết

| Issue | Câu hỏi |
|---|---|
| #10, T044 | Kho cũ đã chốt (22/12): 167 file `dung` (giữ cả 27 văn bản hết hiệu lực), 5 văn bản thêm vào catalog (LD-21b, LD-105–108), 33 link kho cũ chờ chủ dự án mở kiểm (cờ "KIỂM LINK"). Còn: kiểm mẫu, chép file `dung` sang `nhap/{id}/`; xóa `bo` và `Data_Raw_n_Processing/` sau khi B1 chạy đúng |
| #35 | Đang chờ (quyết 22/12): dựng GCP để sau. Khi mở lại: nâng billing tài khoản thứ nhất, bật cảnh báo ngân sách, xin quota L4 ở `us-central1`, rồi chạy thử ngắn (vLLM + Qwen ~14B 4-bit; Qwen-VL ~7B đo CER trên vài ảnh scan; hai model chạy lần lượt trên một L4) và tắt máy |
| T009–T012 | Tạm chờ, quyết sau khi review code parser v1 xong ([kế hoạch parser v2](specs/002-ingestion-v2/notes/parser-v2-plan.md) mục 6): (1) thêm cấp mục án lệ vào schema `structure`/`locator`; (2) `.doc` trên Windows: cho chuyển bằng Word hay chỉ LibreOffice; (3) tên đương sự trong án lệ: giữ hay che trước khi index |
| #18 | Router lĩnh vực: lọc cứng hay lọc mềm? |
| #24 | Xử lý 606 file đã xóa chưa commit ở thư mục cha |
| #32 | AI Studio đẩy lên GitHub theo cơ chế nào? (nhánh `ais/*` phải tách từ `main` mới sau 22/12) |
| — | Vai trò thành viên (`docs/plan.md` mục 10, `Data/danh_muc/members.csv`, trường `Owner` trên Project #5); hiện chỉ tài khoản `tupeueong` cộng tác (quyền Write) |

<!-- status:begin -->
## Số liệu kỹ thuật (tự sinh 2026-12-22 15:13, `python .Agent/scripts/status.py --write`)

**Sức khỏe:** CI main xanh · 31 issue mở · P0 mở 14 · chờ quyết 10 · quá hạn 0 · 0 PR mở · 1 worktree trên máy này

### Mục đang mở

| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |
|---|---|---|---|---|---|---|---|
| `ide/chore-eval-parser-graph` | chore-eval-parser-graph | — | 0/0 | +1 / −0 | — | — | — |

### Agent đang giữ việc

Không có job nào đang giao/chạy/review/kẹt.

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
| Lịch sử git | `main` gộp thành commit gốc `fbdb887` (22/12); clone cũ: `git fetch && git reset --hard origin/main`. Bảo vệ: ruleset `main-guard` + branch protection; PR của chủ dự án merge bằng `--admin` |
| Nhánh `ais/*` chờ thu hoạch | Không |
| Python | 3.14 mặc định, có 3.12; chưa có venv dự án (#25). Test offline: như CI, `uv run --with-requirements` |
| Node / npm | 22.22 / 10.9; CI chưa kiểm `fe/` (đã build tay OK với vite 8.4.5) |
| Docker / Qdrant | Docker cài, daemon tắt; `docker-compose.yml` ghim Qdrant v1.19.1 (chưa chạy thật); chưa có index trên máy |
| `be/.env` | Chưa tạo |
| GPU | Máy dev không có; dùng VM GPU trên GCP (#35) |
| Dữ liệu | **Ngoài repo**, thư mục `Data/` cạnh repo (#17, `be/data_paths.py`, biến `DATA_ROOT`). Chia theo việc: `danh_muc/` (`catalog.csv` 267 dòng, cột `viec_can_lam`, `status`; `LOG.md`; `members.csv`; bảng duyệt T045 ở `de_xuat/`), `nhap/` (DD-43, HN-44), `xu_ly/`, `van_ban/` (trống), `bieu_mau/`. File lao động đợt trước: phân loại xong (T044), vẫn ở `Data_Raw_n_Processing/`, chờ duyệt chuyển. Chuẩn crawl (file 4) và catalog chia sẻ cho người tải qua Drive, không qua GitHub |
| Antigravity CLI | `agy` (`~/.gemini/bin/agy.exe`), giao việc qua `.Agent/scripts/dispatch.py`; chỉ model Gemini; `agy usage` xem quota |
| Công cụ agent | spec-kit 1.5.2.dev0, gh đã đăng nhập; `.claude`/`.agents` là junction → `.Agent`; hook: `core.hooksPath=.Agent/hooks` (`commit-msg` trailer, `pre-commit` chặn commit trên main) |
