---
id: 2026-12-20-02
prev: 2026-12-20-01-v2-setup.md
branch: ide/chore-fresh-identity (worktree .worktrees/chore-fresh-identity) → PR vào main
spec: 001-data-contract (dữ liệu)
commits: c48a10d..(commit của PR này)
author: Claude Code (Opus)
---

# Handoff 2026-12-20-02: README mới, bỏ dữ liệu chưa kiểm, đo dữ liệu lao động theo file 4

## 1. Mục tiêu phiên
Giới thiệu repo như một dự án mới (không dùng từ "nâng cấp"), bỏ dữ liệu không được tin cậy, đọc file 4 (chuẩn crawl)
và ghi các vấn đề của dữ liệu lao động thành issue.

## 2. Đã làm
- Viết lại `README.md`: dự án làm gì, ba lĩnh vực (lao động, hôn nhân và gia đình, đất đai), nguyên tắc, dữ liệu, cách phát
  triển. Tên dự án để "tên tạm", chờ chủ dự án chọn.
- Xóa khỏi `DATA/` 138 file chưa được kiểm: Dân sự, Tố tụng dân sự, Hình sự, Tố tụng hình sự, Hàng hải và
  `CAU_TRUC_THU_MUC.md`. Còn lại 165 file lao động: `DATA/Lao_Dong` (18), `DATA/word` (110), `DATA/legal_forms` (37).
  Các file đã xóa vẫn còn trong lịch sử git.
- `be/tests/test_ingestion.py`: test nhiều lĩnh vực chỉ lấy mẫu từ thư mục lĩnh vực còn tồn tại.
- `docs/issues.md`: ISS-001…003 cập nhật theo số đo mới; mở ISS-021…027.
- Skill `handoff`: `Giữ` chỉ tăng khi handoff ở ngày khác ngày xem lần cuối.

## 3. Kiểm tra và số đo
| Lệnh | Kết quả | File kết quả |
|---|---|---|
| `uv run --no-project --python 3.12 --with python-docx --with numpy python -m unittest tests.test_ingestion` (trong `be/`) | 4/5 đạt, gồm test nhiều lĩnh vực; 1 lỗi `VectorCacheTests` do môi trường tạm thiếu `dotenv`/Qdrant, không liên quan | — |
| Đếm trường metadata release lao động so với file 4 mục 9 | 4/21 trường bắt buộc có giá trị | ISS-022 |
| Đối chiếu danh mục lao động file 4 mục 5 với 61 văn bản release | 6 văn bản thiếu, 12 văn bản cũ thiếu `valid_to` | ISS-023, ISS-024 |

Không chạy: toàn bộ test offline (chưa có venv đủ thư viện, ISS-013).

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| ISS-001 | touched | Thêm số liệu: 15/61 văn bản có ngày thật |
| ISS-002 | touched | Đính chính: 5 văn bản mock, 3 là P0 |
| ISS-003 | touched | Nâng P1; 216/258 nguồn không có URL |
| ISS-004…020 | carried | Cùng ngày mở, `Giữ` không tăng; chờ thảo luận với chủ dự án |
| ISS-021…027 | opened | Vấn đề dữ liệu lao động theo file 4; ISS-027 do việc xóa dữ liệu Dân sự |

## 5. Quyết định mới
- Bỏ khỏi repo mọi dữ liệu ngoài lĩnh vực lao động vì chưa được kiểm (chủ dự án, 20/12).
- README giới thiệu dự án như một dự án mới, không dùng từ "nâng cấp", "v2" (chủ dự án, 20/12).
- Tên dự án: "Trợ lý luật dân sự"; repo đổi thành `ghism137/tro-ly-luat-dan-su` (chủ dự án, 20/12).

## 6. Việc tiếp theo
1. Chủ dự án chọn tên dự án → đổi tiêu đề README, tên repo GitHub (`gh repo rename`), mô tả repo.
2. Thảo luận ISS-001…003, ISS-021…027 rồi tạo issue trên GitHub — bắt đầu từ `docs/issues.md`.
3. Merge PR `ide/chore-fresh-identity` sau khi chủ dự án xem.

## 7. Phiên sau cần biết
- `specs/`, constitution, `STATE.md` vẫn dùng chữ "v2" trong tài liệu nội bộ; chỉ `README.md` (giới thiệu công khai) đã bỏ.
- Code biểu mẫu (`be/forms`) vẫn đọc `DATA/word` và `DATA/legal_forms`, nên chưa xóa hai thư mục này.
