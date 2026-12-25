---
id: 2026-12-24-03
prev: 2026-12-24-02-status-rules-crawl-prep.md
phien: crawl
branch: ide/chore-state-phien (worktree .worktrees/chore-state-phien)
spec: 002-ingestion-v2
commits: commit chứa handoff này
author: Claude Code (Opus)
---

# Handoff 2026-12-24-03: tách việc xử lý dữ liệu (parser, chunking) sang phiên riêng

## 1. Mục tiêu phiên
Chuẩn bị cho phiên mới bàn và thử bộ đọc văn bản, tách cấu trúc, chia chunk trên một số văn bản lao động. Phiên cũ tiếp tục phần crawl và
danh mục.

## 2. Đã làm
- Tìm lại phần đang chờ: `specs/002-ingestion-v2/notes/parser-v2-plan.md` (bản nháp 22/12). Các quyết định ở mục 6 của file đó đã vào
  spec 001, 002; thứ tự làm ở mục 5 chưa bắt đầu.
- Đo 41 file trong `Data/nhap/quy_pham/LD/` và lập danh sách văn bản đề xuất để thử (mục 6).
- File 4 lên bản 2.5 (trang không chặn máy thì máy được tải thẳng).

## 3. Kiểm tra và số đo
| Việc kiểm | Kết quả | File kết quả |
|---|---|---|
| Dạng 41 file LD | 13 có chữ, 4 `.doc`, 1 lẫn một trang ảnh, 21 scan, 2 scan kèm lớp chữ OCR | `Data/xu_ly/kiem_dang_file.csv` |
| Công cụ trên máy | Không có LibreOffice, không có Tesseract | — |
| Code hiện có cho bộ xử lý v2 | Chỉ có `be/intake/file_kind.py` (kiểm dạng file) và 29 ca lỗi của parser v1 | `be/tests/regressions/parser_v1_cases.json` |

Chưa chạy: chưa viết hay chạy dòng code parser v2 nào.

## 4. Rà soát issue
Phiên này không thao tác trên GitHub. Mọi issue giữ như handoff 2026-12-24-02 mục 4, trừ:

| ID | Hành động | Ghi chú |
|---|---|---|
| #22 | touched | 23 trong 41 file LD là scan: cần chọn cách OCR |

## 5. Quyết định mới (chủ dự án, 24/12)
- Phiên parser: bàn và đề xuất phương án trước. Sau đó chỉ làm tới mức chạy thử, được dùng vòng lặp agent đọc kết quả và sửa lỗi.
- Không xử lý toàn bộ dữ liệu. Chọn một số văn bản khác nhau về dạng file, cấu trúc và cấp văn bản (luật, nghị định, thông tư).
- Phiên đó cũng bàn để chốt các điểm spec về xử lý văn bản còn mở.
- Chỉ dùng văn bản lao động trong `Data/nhap/quy_pham/LD/`.

## 6. Việc tiếp theo
**Phiên parser, chunking (phiên mới):**
1. Đọc `parser-v2-plan.md`, `parser-v1-eval.md`, `parser-v1-review.md` (`specs/002-ingestion-v2/notes/`), rồi `spec.md`, `data-model.md` §6,
   `research.md` R2–R6, R17 và `tasks.md` T004–T017. Đọc ở worktree `fix-hieu-luc-sap-toi` khi PR #89 chưa merge, vì bản trên `main` cũ hơn.
2. Trình chủ dự án phương án và danh sách file code. Được đồng ý mới viết code.
3. Chạy thử trên bộ mẫu, báo kết quả rồi dừng.

Bộ mẫu đề xuất (số Điều đếm bằng mẫu dòng "Điều N", chưa đối chiếu với văn bản):

| Cấp | File | Dạng | Lý do chọn |
|---|---|---|---|
| Luật | `LD-06.docx` | docx | VBHN Luật BHXH, có chú thích Word, 141 Điều, 11 Chương |
| Luật | `LD-24b.pdf` | PDF có chữ, 57 trang | VBHN, chú thích trong PDF, 96 Điều |
| Luật | `LD-119.pdf` | PDF có chữ, 1 trang ảnh | Luật sửa nhiều luật: có phần trích dẫn trong ngoặc |
| Luật | `LD-19.doc` | `.doc` | VBHN Luật Công đoàn, thử đường chuyển `.doc` |
| Nghị định | `LD-111.pdf`, `LD-111_pl01.pdf` | PDF có chữ | Văn bản ngắn, phụ lục là file riêng |
| Nghị định | `LD-15b.pdf` | PDF có chữ, 63 trang | VBHN của bộ, có phụ lục và mẫu |
| Nghị định | `LD-112.pdf` | Scan, 13 trang | Nghị định sửa đổi, thử OCR |
| Thông tư | `LD-31.pdf` | PDF có chữ, 37 trang | Có Chương và nhiều phụ lục |
| Thông tư | `LD-43.pdf` | PDF có chữ, 29 trang | Nhiều bảng định mức, đơn giá |
| Thông tư | `LD-117.pdf` | Scan, 6 trang | Bảng giá dạng ảnh |

**Phiên crawl (phiên cũ):** như handoff 2026-12-24-02 mục 6.

## 7. Phiên sau cần biết
Các điểm phải hỏi chủ dự án trước khi viết code:
- Spec 002 còn Draft. Chủ dự án chưa trả lời câu "spec chưa Approved thì agent có được viết code không"; code thử đặt ở đâu cũng cần chốt.
- Scan: kế hoạch cũ cho dừng ở B1 chờ spec 009, nhưng 23 trong 41 file là scan. Chọn cách OCR hay để scan ngoài đợt thử (#22)?
- `.doc`: đã chốt dùng LibreOffice, không dùng Word COM, mà máy chưa có LibreOffice. Trang Công báo của bốn file `.doc` có cả bản PDF.
- Chia theo ngữ nghĩa cần BGE-M3. Đề xuất: đợt thử chia theo cấu trúc trước, phần ngữ nghĩa dùng embedding giả để kiểm thuật toán.

Spec về xử lý văn bản chưa chốt, bàn luôn trong phiên parser (chủ dự án yêu cầu 24/12):

| Điểm | Ở đâu | Cần cho đợt thử? |
|---|---|---|
| Duyệt spec 001, 002 (đang Draft), sau khi merge PR #89 | `spec.md` của hai spec | Có |
| Kiến trúc và thứ tự làm parser v2 | `notes/parser-v2-plan.md` mục 3, 5 | Có |
| Cách đọc scan văn bản pháp luật (công khai, không phải tài liệu người dùng) | spec 009 FR-005, FR-008; #22 | Có |
| Ngưỡng `CHUNK_MIN_CHARS`, `CHUNK_MAX_CHARS`, chỗ cắt theo ngữ nghĩa | spec 002 FR-006, research R17 | Đợt thử cho số đo rồi chốt |
| Khoảng thời gian "sắp có hiệu lực" và cách chọn VBHN khi truy xuất | spec 002 FR-004, data-model §12; #93 | Không, là phần truy xuất |
| Lọc lĩnh vực cứng hay mềm | spec 002 FR-011; #18 | Không, là phần truy xuất |
| Nơi đặt danh sách nguồn chính thống dùng chung | spec 001 FR-003; #92 | Không |

Quyết định nào của chủ dự án làm đổi spec thì ghi vào spec bằng commit riêng (`branching.md` mục 4). Chỉ chủ dự án đổi `Status`.

Giới hạn của vòng lặp agent: sửa code, không sửa file gốc trong `Data/nhap/`, không sửa kết quả kỳ vọng hay ca thử cho qua; đặt trước số
vòng tối đa; lỗi mới thì thêm ca thử (repo công khai: chỉ dùng văn bản tổng hợp, tên giả). Kết quả thử để ở `Data/xu_ly/thu_nghiem/`, không ghi
`manifest.jsonl`, `Data/van_ban/`, Qdrant hay danh mục: phiên crawl đang sửa `Data/danh_muc/`.
