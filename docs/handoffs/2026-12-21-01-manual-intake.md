---
id: 2026-12-21-01
prev: 2026-12-20-06-worktree-jobs.md
branch: ide/chore-handoff-1221 (worktree .worktrees/chore-handoff-1221) → PR vào main
spec: 001-data-contract, 002-ingestion-v2
commits: 2a11732..b208b18 (PR #44, #45, #46) + commit handoff này
author: Claude Code (Opus)
---

# Handoff 2026-12-21-01: AGENTS.md mới, chuẩn dữ liệu có bằng chứng, quy trình xử lý văn bản tải tay

## 1. Mục tiêu phiên
Viết lại `AGENTS.md` (#31); rà file 4 (chuẩn crawl) xem đã đủ chưa; chốt cách xử lý tự động sau khi tải tay văn bản
luật; nơi lưu link nguồn.

## 2. Đã làm
- `AGENTS.md` 210 → 110 dòng: điểm vào chung cho mọi agent (Claude, Gemini, GPT); `CLAUDE.md` chỉ còn phần riêng của
  Claude Code; README trỏ issue sang GitHub (PR #44, đóng #31).
- Spec 001 thay file 4 mục 9 làm chuẩn metadata (PR #45): `relations.jsonl` cấp Điều/Khoản/Điểm có ngày hiệu lực (US4);
  `provenance` với câu trích nguyên văn được máy đối chiếu (FR-014–016); docx bắt buộc, PDF không bắt buộc, PDF có lớp
  chữ không OCR (FR-012); bản lưu trang nguồn `__nguon.html` (FR-013); mã thành viên thay tên (FR-019); quy tắc
  `chunk_id`, chú thích tách khỏi nội dung, bảng Markdown (FR-020); JSON Schema trong `contracts/` (FR-021).
- Spec 002: quy trình B1–B5 từ `DATA_v2/_inbox/{id}/` tới `manifest.jsonl` (US0, FR-012–018). B1, B2, B4 là code chạy
  offline; B3 do agent trong IDE (Gemini trong Antigravity) đề xuất kèm câu trích, không gọi API model; B5 người duyệt
  khác người tải (PR #46).
- `DATA_v2/catalog.csv`: 56 dòng sinh từ file 4 mục 5–8 (21 LD, 11 HN, 15 DD, 9 dùng chung), là nơi duy nhất ghi link
  nguồn và tiến độ tải; `DATA_v2/members.csv` chỉ có mã thành viên (PR #46).
- File 4 lên bản 1.1 (ngoài repo, trong `../Doc_for_v2/`): tải tay, chỉ cần docx, lưu trang nguồn, mục catalog,
  metadata theo spec 001, quy trình người tải 4 bước + quy trình tự động B1–B5, checklist ghi rõ máy kiểm/người kiểm.
  **Lưu thành file riêng `… (v2) - ban 1.1.docx`** vì file gốc đang mở, chưa ghi đè được.

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `jsonschema` (draft 2020-12) trên 22 ca đúng/sai | 22/22 đúng: 6 dạng `doc_id` của file 4 được nhận; thiếu bằng chứng, tên thật, VBHN thiếu `consolidated_through`, thiếu trang nguồn, quan hệ thiếu ngày, vị trí dạng chữ đều bị chặn | — |
| Kiểm mọi đường dẫn nhắc trong `AGENTS.md`/`CLAUDE.md` | Đều tồn tại | — |
| File 4: `validate.py` (XSD) + xuất PDF qua Word, xem trang 1, 3, 5, 16, 18 | Qua; định dạng, danh sách, font mã đúng | — |
| CI `backend-tests` trên PR #44, #45, #46 | Xanh | — |

Không chạy: chưa có code cho B1–B5 (mới ở mức spec).

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #31 | closed | PR #44 |
| #3, #5, #7, #8, #10 | touched | Chuẩn và quy trình mới ngăn lỗi tái diễn; dữ liệu 61 văn bản cũ chưa sửa (comment trên issue) |
| #17 | touched | `_inbox/`, `_work/` tạm không commit |
| #21 | touched | Bỏ hướng API vbpl.vn; còn câu hỏi dịch vụ search |
| #22 | touched | PDF có lớp chữ không OCR đã chốt; VLM hay OCR cục bộ còn mở |
| #1, #4, #6, #9, #11 | carried (Giữ 1) | Nhóm dữ liệu tạm gác |
| Các issue còn lại | carried (Giữ 1) | Chưa đụng tới trong phiên |

## 5. Quyết định mới (chủ dự án, 21/12)
- Văn bản tải tay: cổng chính thống chặn tải tự động; không xin API vbpl (tài khoản chỉ cấp cho đơn vị được duyệt).
- Chỉ tải docx; PDF chỉ khi không có bản chữ; không OCR PDF có lớp chữ.
- Xử lý sau khi tải do Gemini trong Antigravity làm, không gọi API; mọi giá trị agent trích phải có câu trích nguyên văn.
- Đồng ý các sửa đổi metadata (quan hệ cấp Điều, hiệu lực từng phần, bằng chứng, bí danh, trang nguồn, JSON Schema).
- Link nguồn và tiến độ tải lưu ở `DATA_v2/catalog.csv` (đề xuất của agent, đã triển khai; chủ dự án có thể đổi).

## 6. Việc tiếp theo
1. Thay file 4 gốc bằng bản 1.1 (đóng file gốc rồi đổi tên) và gửi cho người tải; giao dòng trong `catalog.csv`
   (cột `assignee`) — bắt đầu từ: `DATA_v2/catalog.csv`, lọc `priority = P0`.
2. `/speckit-clarify` spec 001 (2 câu: nguồn metadata 61 văn bản #3, nơi lưu file gốc #17) rồi `/speckit-plan` — bắt
   đầu từ: `python .Agent/scripts/wt.py new 001-data-contract`.
3. Viết lời giao việc mẫu cho B3 (spec 002 FR-015) để Gemini làm theo.

## 7. Phiên sau cần biết
- Skill `handoff` không gọi được khi phiên Claude Code mở từ thư mục cha của repo (skill chỉ áp cho file trong repo);
  mở phiên tại thư mục repo, hoặc đọc `.Agent/skills/handoff/SKILL.md` và làm theo.
- `wt.py prune` / `git worktree remove` báo "Permission denied" khi phiên đang đứng trong worktree cần gỡ: chuyển ra
  thư mục repo rồi `rm -rf .worktrees/<tên>` và `git worktree prune`.
- `catalog.csv` lưu UTF-8 có BOM để Excel mở đúng tiếng Việt; khi sửa bằng Excel chọn "CSV UTF-8".
- 3 dòng catalog chưa có số hiệu (HN-06, DD-02, DD-15) và các dòng gộp nhiều văn bản (ví dụ LD-21) phải tách/tra trước khi tải.
