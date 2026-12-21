---
id: 2026-12-21-02
prev: 2026-12-21-01-manual-intake.md
branch: ide/002-ingestion-v2 (worktree .worktrees/002-ingestion-v2) → PR #49
spec: 002-ingestion-v2 (001-data-contract sửa kèm)
commits: e3c39f1..2138829 (PR #49, chưa merge) + thay đổi chưa commit (xem mục 7)
author: Claude Code (Opus) điều phối; worker Antigravity (Gemini Hydrogen/Carbon, Claude Sonnet trong Antigravity)
---

# Handoff 2026-12-21-02: dữ liệu ra ngoài repo theo việc, giao việc cho Antigravity bằng `agy`, đánh giá kho lao động cũ

## 1. Mục tiêu phiên
Plan và tasks spec 002; đưa toàn bộ dữ liệu ra ngoài repo và sắp theo việc (không cũ/mới); đánh giá kho dữ liệu lao động
cũ (T044) và mở rộng danh mục tải (T045) bằng agent Antigravity do điều phối viên tự giao.

## 2. Đã làm
- Skill B3 `.Agent/skills/intake-b3/` (PR #48, đã merge); spec 002 plan, research, data-model, contracts, quickstart,
  tasks (PR #49, chưa merge).
- Dữ liệu ra ngoài repo (PR #50, đã merge; đóng #17). Sau đó chia theo việc: `Data/danh_muc/`, `nhap/`, `xu_ly/`,
  `van_ban/`, `bieu_mau/`; bỏ `DATA`, `DATA_v2`, `_inbox`, `_kho_cu`. `be/data_paths.py` có `catalog_dir`, `inbox_dir`,
  `work_dir`, `docs_dir`, `forms_dir`; `be/forms` đọc `bieu_mau/`; B1 đặt bản chép trong `xu_ly/{id}/`, B5 chép vào
  `van_ban/` (commit `2138829`).
- Kho `Data/Data_Raw_n_Processing`: xóa reports, `_archive`, code pipeline cũ, `.env`, sản phẩm xử lý (staging,
  releases, cleaned, chunks.jsonl); còn 375 file raw (thêm 18 docx `Lao_Dong` không rõ nguồn).
- Giao việc cho Antigravity không cần dán tay: `.Agent/scripts/dispatch.py` (chép từ dự án khác của chủ dự án, sửa cho
  repo này), gate `.Agent/scripts/agy_gate.py` + `.Agent/hooks.json`, `.Agent/agy/model_chains.json` (chỉ Gemini),
  `report.schema.json`; `model-routing.md` mục 3. **Chưa commit.**
- T044: tiền xử lý bằng script (trích chữ, gợi ý máy, 21 bản trùng byte → `bo`), 9 lô qua `agy`; gộp vào
  `Data/Data_Raw_n_Processing/danh_gia_raw.csv`: **166 dùng (tạm), 208 bỏ, 1 chờ quyết**; 166 file thuộc 88 văn bản.
  Tra hiệu lực 88 văn bản: `danh_gia/hieu_luc_{1,2}_ra.csv` (con 41, hết 26, hết một phần 20, ? 1). **Chưa áp** vào bảng chính.
- T045: HN xong, `Data/danh_muc/de_xuat/de_xuat_HN.csv` (33 văn bản: P0 4, P1 16, P2 11, P3 2). LD, DD, CH1, CH2 chưa có.
- Spec 002 R3/T009: xử lý số tự đánh của Word (`w:numPr`).

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `uv run --no-project --with-requirements <req-ci> python -m unittest discover -s tests` (trong `be/`) | 212 OK (1 skip); `DATA_ROOT` rỗng: 212 OK (17 skip) | — |
| Gate: 16 ca JSON mẫu vào `agy_gate.py` (+2 ca web) | 18/18 đúng (chặn `.Agent/`, `.env`, push, ghi ngoài thư mục cho phép; cho phép web, `git status`, unittest) | `.handoff/gate.log` (không commit) |
| `agy` thật: hook có chạy | Có (mỗi lượt ghi vào `.handoff/gate.log`) | `.handoff/inbox/*.json` (báo cáo worker) |
| Quota (`agy usage`) | Hydrogen-low: 8 lô T044 ≈ 7% cửa sổ 5 giờ Gemini; Carbon-medium: 3 thẻ ≈ 65% và hết quota; Hydrogen-medium HN ≈ 186k token, 4,6 phút; Claude Sonnet trong Antigravity: 5 thẻ T045 bị chặn vì thẻ ghi sai công cụ, tốn ≈ 56% cửa sổ 5 giờ pool đó | — |

Chưa chạy: kiểm mẫu kết quả T044 và bảng hiệu lực; CI cho thay đổi chưa commit.

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #17 | closed | Dữ liệu ngoài repo (PR #50), cấu trúc theo việc ở PR #49 |
| #51 | opened | Lịch sử commit kế thừa từ v1 ghi sai tác giả; hướng đã chốt: không tạo repo mới, làm sau #52 |
| #52 | opened | Bỏ bộ tính toán v1 + mọi code còn lại từ commit của tài khoản khác (sau khi PR #49 merge) |
| #1 | touched | Comment: bỏ sửa metadata cũ, thay bằng đánh giá dùng/bỏ T044 + nhập lại qua B1–B5 |
| #3, #4, #5, #6, #7, #8, #9, #10 | touched | Theo #1: dữ liệu cũ không sửa tại chỗ; T044 đã phân loại, T045 bổ sung văn bản thiếu (#9) |
| #21 | touched | Comment: tra hiệu lực bằng `search_web` của `agy`; bằng chứng = kết quả khớp tiêu đề |
| #11 | carried (Giữ 1) | Biểu mẫu tk01–tk09 chưa đụng; đã dời sang `Data/bieu_mau/them/` |
| #26, #33 | touched | Sẽ đóng (not planned) khi làm #52; thay bằng spec 006 |
| #14, #15, #16, #18, #19, #20, #22, #23, #24, #25, #27, #28, #29, #30, #32, #35, #36, #37, #38, #39 | carried (Giữ 1) | Chưa đụng; cùng ngày với handoff trước nên `Giữ` không tăng |

## 5. Quyết định mới (chủ dự án, 21/12)
- Dữ liệu chỉ có hai loại: đang dùng hoặc xóa; sắp theo việc, không có cũ/mới hay phiên bản trong tên thư mục, trường.
- File lao động đợt trước: không truy người tải, nguồn, thời điểm; coi là chủ dự án tải (`m1`). File lỗi thời/bị thay
  thế, trùng, không phải văn bản, chất lượng kém → bỏ.
- Điều phối viên tự giao việc cho Antigravity qua `agy`; **chỉ dùng Gemini trong Antigravity và Claude Pro**, không
  dùng Claude/GPT trong Antigravity.
- Bằng chứng web: kết quả `search_web` có tiêu đề khớp văn bản được tin; ghi URL, tiêu đề, đoạn trích để người khác kiểm.
- Không commit/đẩy giữa chừng: làm xong, liệt kê chỗ thiếu, đề xuất commit, chờ duyệt.
- Mở rộng danh mục lên ~130–180 văn bản còn hiệu lực (T045).
- Commit gốc `1726187` (chép khối 197 file) là code của chủ dự án; 130 commit tài khoản `tupeueong` là chủ dự án làm.
- Bỏ toàn bộ bộ tính toán v1 (`be/rules/`, `be/legal_tools/`, router tool), bất kể ai commit, và mọi code còn lại từ
  commit của tài khoản AChingNoLu; làm lại trong spec 006 (#52, sau khi PR #49 merge). Sau đó thay lịch sử `main` bằng
  một commit gốc mang tên chủ dự án, không tạo repo mới (#51).
- Đã kiểm `.env` từng bị commit trong lịch sử: các khóa API đều trống, không lộ secret.

## 6. Việc tiếp theo
1. Chạy nốt T045 (DD, CH1, CH2, LD) bằng Hydrogen-medium khi quota 5 giờ Gemini hồi — bắt đầu từ:
   `.handoff/cards/T045h-{DD,CH1,CH2}.md` (thẻ LD: copy `T045-LD.md` thành `T045h-LD.md`, thêm đoạn "Tiết kiệm quota"),
   `python .Agent/scripts/dispatch.py 002-ingestion-v2 <card> --model gemini-4-hydrogen-medium --add-dir <Data>
   --write-allow <Data>/Data_Raw_n_Processing/danh_gia --write-allow <Data>/danh_muc/de_xuat --timeout 45m`, chạy từng thẻ.
2. Áp bảng hiệu lực vào `danh_gia_raw.csv` (văn bản `het` → file `bo`), kiểm mẫu (20 dòng ngẫu nhiên, mọi dòng `het`,
   dòng trống), báo chủ dự án; sau khi duyệt: chuyển file `dung` vào `Data/nhap/{id}/`, xóa file `bo` và
   `Data_Raw_n_Processing/`.
3. Gộp đề xuất T045, gán `id`, trình duyệt → cập nhật `catalog.csv` và file 4; rồi đề xuất commit hạ tầng `agy` + notes và
   merge PR #49. Sau merge: #52 (bỏ bộ tính toán v1), rồi #51 (một commit gốc).

## 7. Phiên sau cần biết
- **Chưa commit** trên nhánh `ide/002-ingestion-v2`: `.Agent/scripts/dispatch.py`, `agy_gate.py`, `.Agent/hooks.json`,
  `.Agent/agy/`, `.Agent/rules/model-routing.md`, `.gitignore` (`.handoff/`), `notes/dispatch-plan.md`,
  `notes/catalog-research.md`, `tasks.md` (T044/T045 `[kẹt]`), handoff này, `STATE.md`. Chờ chủ dự án duyệt commit.
- `main` vẫn đọc `Data/DATA` (PR #50); thư mục đó đã đổi thành `bieu_mau/` → phần biểu mẫu trên `main` không thấy dữ liệu
  tới khi PR #49 merge.
- `agy -p` (chạy nền) chỉ có `search_web`, không có công cụ mở trang; link trả về là link chuyển hướng tạm của Google.
  Không ghi trong thẻ việc công cụ chưa kiểm là có.
- Carbon-medium rất tốn quota (3 thẻ ≈ 65% cửa sổ 5 giờ); Hydrogen-low đủ cho việc đọc và phân loại.
- `dispatch.py` ghi đè `<worktree>/.handoff/gate_allow.json` mỗi lần giao: các thẻ chạy song song trong cùng worktree phải
  truyền cùng bộ `--write-allow`.
- Bảng hiệu lực có vài chuỗi thay thế cần kiểm kỹ (ví dụ 44/2019 → 108/2021 → 42/2023 → 75/2024 → 162/2026).
- Hook toàn cục của Antigravity trên máy dev (thư mục cấu hình Gemini của người dùng) trỏ tới đường dẫn đã không còn của
  dự án khác: hook đó không chạy. Repo này dùng hook riêng trong `.Agent/hooks.json`. Việc sửa thuộc chủ dự án.
- Danh sách contributors: chủ dự án muốn chỉ còn phần của mình; hướng làm ở #52 rồi #51.
