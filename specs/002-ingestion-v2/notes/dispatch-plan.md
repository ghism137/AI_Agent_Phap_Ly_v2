# Plan chia việc T044, T045 qua Antigravity (`agy`) — chờ chủ dự án duyệt

Trạng thái: **đã duyệt và chạy 2026-12-21**; kết quả và thay đổi so với plan (chỉ Gemini, bằng chứng `search_web`): handoff `docs/handoffs/2026-12-21-02-agy-dispatch-data-audit.md`.

## 0. Hiện trạng đo được (2026-12-21)

- `agy` có ở `~/.gemini/bin/agy.exe`; `agy usage`: Gemini 100% (5 giờ, tuần), Claude và GPT trong Antigravity 100%.
- Model có: Gemini 4 Neon / Carbon / Hydrogen (low…xhigh), Gemini Helium (low…xhigh), Claude Opus/Sonnet 5.5 (low…high).
- Số đo từ vi-tinh: mỗi lượt `agy -p` tốn tối thiểu ~33k token đầu vào; 10 lượt thử ngắn = 17% cửa sổ 5 giờ, 7% tuần
  của pool Gemini. Quota Gemini là tài nguyên khan hiếm.
- **Hook toàn cục hỏng**: `~/.gemini/config/hooks.json` trỏ tới
  gate của một dự án khác ở đường dẫn đã không còn tồn tại. Antigravity bỏ qua hook lỗi
  (fail open), nên hiện **mọi** phiên Antigravity, kể cả vi-tinh, đang chạy không có cổng. Chỉ chủ dự án sửa file này
  (luật vi-tinh). Repo này sẽ dùng hook riêng trong `.Agent/hooks.json` (`.agents` → `.Agent`), không phụ thuộc file đó.
- T044: 375 file (117 MB): `word` 184, `manual_md` 102, `official` 53, `Lao_Dong` 18, `PD4` 14, `hf` 4. 21 bản trùng
  từng byte. 61 văn bản đã đăng ký + 101 file chưa đăng ký.

## 1. Pha 0 — Dựng hạ tầng (Opus, không gọi `agy`)

| Bước | Việc | File |
|---|---|---|
| 0.1 | Chép và sửa `dispatch.py`: worktree `.worktrees/<mục>`, inbox `.handoff/inbox/`, lời mở đầu và `SHELL_RULES` của repo này, thêm `--add-dir` (cho worker đọc/ghi `Data/` ngoài repo) | `.Agent/scripts/dispatch.py` |
| 0.2 | Viết lại `agy_gate.py` tự chứa (repo này không có `spec_gate.py`): chặn ghi `.Agent/`, `.specify/`, `.github/`, `.env*`, `STATE.md`; chặn push, xóa branch, `reset --hard`, `--no-verify`; lệnh shell tự cho phép: đọc file, `git status/diff/log`, `python -m unittest`; còn lại `ask` (headless = từ chối). Lỗi nội bộ → `deny` | `.Agent/scripts/agy_gate.py`, `.Agent/hooks.json` |
| 0.3 | `model_chains.json` (mục 4), `report.schema.json` (giữ nguyên của vi-tinh) | `.Agent/agy/` |
| 0.4 | `.gitignore` thêm `.handoff/`; `model-routing.md` mục 3 ghi cách giao qua `dispatch.py` | |
| 0.5 | Test offline cho gate (đưa JSON mẫu vào stdin: ghi `.Agent/` bị chặn, ghi `Data/` qua, `git push` bị chặn); `dispatch.py --usage`, `--dry-run` | `be/tests/` hoặc script tạm |

## 2. Pha 1 — T044 đánh giá 375 file

**1a. Tiền xử lý bằng script (Opus, không LLM) — giảm token cho Gemini:**
- Trích chữ mỗi file (docx: `document.xml`; pdf: `pypdf`; md/html: đọc thẳng; zip: liệt kê) ra
  `Data/Data_Raw_n_Processing/danh_gia/text/<stt>.txt`: 3.000 ký tự đầu + 2.000 ký tự cuối + số ký tự.
- Tự điền gợi ý máy đo được: `rong`, `khong_mo_duoc`, `anh_scan` (PDF < 200 ký tự/trang), `loi_font` (tỷ lệ ký tự lạ),
  số hiệu bắt bằng regex ở phần đầu.
- 21 bản trùng từng byte: điền sẵn `bo` (luật 2), không gửi cho Gemini.
- Nhóm các file còn lại theo văn bản (số hiệu đọc được, `so_hieu_kho`), để các bản của cùng một văn bản nằm chung một lô
  và Gemini chọn được bản tốt nhất.

**1b. Thẻ việc (card):** khoảng 8 lô, mỗi lô 40–50 file (theo nhóm văn bản). Worker đọc `text/<stt>.txt` (đọc file gốc
khi cần), kiểm hiệu lực **một lần cho mỗi văn bản** trên vbpl.vn, ghi `danh_gia/lo_NN.csv` (cùng cột với
`danh_gia_raw.csv`). Worker không sửa repo, không sửa/xóa file raw.

**1c. Chạy:** từ worktree `002-ingestion-v2`, `agy` với `--add-dir <Data>`; tối đa 3 lô cùng lúc; kiểm `--usage` trước
mỗi đợt, Gemini 5 giờ < 30% thì dừng giao, chờ hồi.

**1d. Kiểm (Opus):** gộp 8 lô vào `danh_gia_raw.csv`; đọc lại 20 dòng ngẫu nhiên, mọi dòng trống, mọi dòng lệch số
hiệu, mọi dòng `bo` vì lỗi thời (đối chiếu trang hiệu lực).

## 3. Pha 2 — T045 tra cứu danh mục

- 5 card: LD, HN, DD, CH-1 (BLDS, BLTTDS, án phí, thi hành án, hòa giải, giao dịch điện tử, trợ giúp pháp lý),
  CH-2 (án lệ, biểu mẫu tố tụng). Lời giao việc theo `notes/catalog-research.md`; ra `Data/danh_muc/de_xuat_<MA>.csv`.
- Chạy trên **pool Claude-trong-Antigravity** để không tranh quota Gemini với T044, nên chạy song song được với T044.
- Kiểm (Opus): mở 15 link mỗi lĩnh vực, mọi dòng P0, mọi đề xuất "sửa dòng hiện có"; gộp, bỏ trùng, gán `id`.

## 4. Chọn model

| Việc | Đề xuất chính | Dự phòng | Lý do |
|---|---|---|---|
| T044 (đọc, phân loại, tra hiệu lực) | `gemini-4-hydrogen-low` | `gemini-4-neon-low` → `gemini-helium-low` → `claude-sonnet-5-5-low` | Việc đọc và phân loại; Hydrogen là model Antigravity dùng làm executor |
| T045 (tra web, phán đoán hiệu lực, nhiều bẫy luật mới 2024–2026) | `claude-sonnet-5-5-medium` (pool Claude-AG) | `gemini-4-carbon-medium` | Cần cẩn thận, không bịa; tách pool với T044 |
| Thử trước (bake-off nhỏ) | 1 lô 10 file chạy trên Hydrogen-low, Neon-low, Helium-low | | So sánh độ đúng (Opus chấm), số lần bị chặn, % quota; chọn model cho 7 lô còn lại |

## 5. Ước tính quota

- Bake-off: 3 lượt nhỏ ≈ 5–8% cửa sổ 5 giờ Gemini.
- T044: 8 lô nặng (mỗi lô đọc ~50 file + tra web) ≈ 40–70% cửa sổ 5 giờ Gemini, có thể phải chia hai cửa sổ.
- T045: 5 lượt dài trên pool Claude-AG ≈ 50–80% cửa sổ 5 giờ của pool đó.
- Claude Pro (phiên này): dựng Pha 0, tiền xử lý, kiểm và gộp. Không dùng subagent Claude Pro trừ khi hai pool Antigravity cạn.

## 6. Sau khi chạy xong (chưa làm, chờ duyệt từng bước)

1. Báo cáo: số `dung`/`bo` theo lý do; văn bản trong danh mục chưa có file; file dùng được nhưng ngoài danh mục; danh
   mục đề xuất (T045).
2. Chủ dự án duyệt → chuyển file `dung` vào `Data/nhap/quy_pham/`, xóa file `bo`, xóa `Data_Raw_n_Processing/`; cập nhật
   `catalog.csv`, file 4.
3. Đề xuất commit (hạ tầng `.Agent/`, notes, tasks) và PR → chủ dự án duyệt mới đẩy.

## 7. Cần chủ dự án quyết

1. Duyệt Pha 0 (dựng `dispatch.py`, gate, hook trong `.Agent/`).
2. Cho chạy bake-off (3 lượt nhỏ) rồi tự chọn model T044 theo kết quả, hay chỉ định model luôn.
3. T045 chạy trên pool Claude-AG (Sonnet medium) hay Gemini (Carbon medium).
4. Sửa hook toàn cục hỏng trong thư mục cấu hình Gemini của người dùng (việc của chủ dự án): trỏ lại đường dẫn đúng của
   gate dự án kia.