# Tổng hợp review code bộ nhập liệu v1 (22/12/2026)

Phạm vi: `be/ingestion/loader.py`, `cleaner.py`, `legal_parser.py`, `chunker.py`, `indexer.py` và
`be/tests/test_ingestion.py`. Tiêu chí: logic đúng/sai và chất lượng code. Số đo trên dữ liệu thật ở
[parser-v1-eval.md](parser-v1-eval.md); hướng làm lại ở [parser-v2-plan.md](parser-v2-plan.md).

## Cách review

- Hai reviewer độc lập qua Antigravity, chỉ đọc code, cùng một phiếu giao việc, không xem đánh giá của điều phối viên:
  Gemini 4 Carbon High và Claude Sonnet 5.5 High. Sonnet thay GPT vì Antigravity không có GPT; chủ dự án cho phép ngoại lệ
  với quy tắc "chỉ Gemini trong Antigravity" cho lần này.
- Cả hai không chạy được test (máy thiếu `python-docx`, chưa có venv dự án, #25). Điều phối viên chạy lại 10 lỗi quan
  trọng nhất trên code thật: cả 10 tái hiện được.
- Bản đầy đủ của từng reviewer: `.handoff/review/parser-v1-gemini.md`, `parser-v1-claude-sonnet.md` trong worktree
  `chore-eval-parser-graph` (thư mục `.handoff/` không commit).

## Điểm và kết luận

| File | Logic (Sonnet / Gemini) | Chất lượng code (Sonnet / Gemini) | Kết luận chung |
|---|---|---|---|
| `loader.py` | 4 / 3 | 5 / 5 | Viết lại |
| `legal_parser.py` | 4 / 4 | 6 / 6.5 | Viết lại phần tách cấu trúc và cắt chunk |
| `chunker.py` | 6 / 5.5 | 6 / 6.5 | Viết lại cho v2 (đọc manifest); v1 giữ cho collection cũ |
| `indexer.py` | 7 / 6 | 6 / 7.5 | Giữ, sửa nhỏ |
| `cleaner.py` | 8 / 7 | 8 / 8 | Giữ, sửa nhỏ |

Trung bình: logic khoảng 5/10, chất lượng code khoảng 6,5/10, khớp nhận xét "trung bình" của chủ dự án. Hai reviewer
chỉ khác nhau ở `chunker.py` (sửa nhỏ hay viết lại); vì v2 đọc `manifest.jsonl` chứ không quét thư mục, chọn viết lại.
Code v1 giữ nguyên cho collection `legal_chunks` (spec 002 FR-009).

## Lỗi đã chạy lại và xác nhận

| # | Lỗi | Vị trí | Ai phát hiện |
|---|---|---|---|
| 1 | `point` của chunk luôn rỗng: không bao giờ tách tới Điểm, Khoản dài bị cắt theo ký tự | `legal_parser.py` `_join_segments`, `_group_by_clause` | Gemini |
| 2 | Điều dài hơn 2.000 ký tự sinh chunk chỉ có dòng tiêu đề (vd 26 ký tự); chunk Khoản sau mất tên Điều | `_chunk_segments` | Gemini |
| 3 | Đoạn dài chỉ ngăn bằng `;` bị cắt thành mảnh 1 hoặc 3 ký tự | `_split_long_segment` | Cả hai |
| 4 | "Điều 12đ" thành "Điều 12" (trùng Điều 12 gốc) | `ARTICLE_RE` | Gemini |
| 5 | Dòng "Chương trình …" thành tiêu đề Chương; phần còn lại của Điều mất nhãn, bị ghép sang Điều sau | `CHAPTER_RE` | Cả hai |
| 6 | "1)", "2)" dưới một Điểm thành Khoản 1, Khoản 2 | `CLAUSE_RE` | Cả hai |
| 7 | Câu "Điều 15 của Nghị định này …" ở đầu dòng thành Điều mới | `ARTICLE_RE` | Cả hai |
| 8 | "có hiệu lực thi hành từ ngày …" không đọc được ngày hiệu lực | `loader._extract_effective_date` | Cả hai |
| 9 | Payload Qdrant thiếu `effective_date`, `document_role`, `related_documents`, `source_path`, `start_offset`, `end_offset` | `retrieval/qdrant_store.py` `LAW_PAYLOAD_KEYS` | Gemini |
| 10 | `status = "in_force"` gán cứng cho mọi văn bản, đưa cả vào văn bản embedding | `loader.py`, `indexer.build_retrieval_text` | Cả hai |

## Lỗi khác (rõ từ code, chưa chạy lại)

- **Đọc docx (`loader.py`):** mất số Điều/Khoản do Word tự đánh (`w:numPr`) và chú thích; ô gộp bảng lặp chữ; khối
  `w:sdt` và bảng lồng bị bỏ im lặng; nhận cả file khóa `~$*.docx`; `.DOC` hoa trên Linux bị nạp hai lần.
- **Metadata (`loader.py`):** `doc_type`/`domain` suy từ tên thư mục, khóa lạ không báo lỗi; `year` lấy nhầm năm của văn
  bản căn cứ; dữ liệu của một văn bản cụ thể (`attachfile001`, TT 11/2020) viết cứng trong code; so khớp trên chữ chưa NFC.
- **Cuối văn bản (`legal_parser.py`):** Nơi nhận, chữ ký, Phụ lục, mẫu biểu thành Khoản/Điểm của Điều cuối; không có cấp
  Phần/Mục/Tiểu mục; phần trích trong văn bản sửa đổi làm sai nhãn Khoản.
- **Định danh:** `chunk_id` phụ thuộc đường dẫn tuyệt đối và số thứ tự chunk: chạy ở máy khác sinh chunk trùng thay vì ghi đè.
- **`chunker.py`:** ghi đè đầu ra khi có văn bản lỗi; không có văn bản nào thì ghi `[]` mà vẫn thoát 0; ghi không nguyên tử.
- **`indexer.py`:** tin cache vector cũ chỉ theo số lượng khi thiếu `.sha256`; checksum không gồm tên model và số chiều;
  `content` rỗng hoặc `None` vẫn được embed; nhiều file đầu vào cùng tên dùng chung một file cache.
- **`cleaner.py`:** không bỏ BOM, zero-width; định nghĩa "dòng" khác parser (`split("\n")` và `splitlines`).

## Thiếu test

| Phần | Hiện có | Thiếu |
|---|---|---|
| **`cleaner.py`** | **Không có test nào** (chỉ được gọi gián tiếp) | NFC/NFD, `\r\n` và `\r`, gộp dòng trống, BOM, zero-width, `\x0b` `\x0c` `\u2028`, `\x1c`–`\x1f` |
| **`loader.py`** | **Không có test offline**; chỉ test dữ liệu thật, luôn bỏ qua trên CI và có thể hỏng với layout `Data/van_ban` | Đọc docx tổng hợp (bảng, ô gộp, `w:numPr`, chú thích, `w:sdt`); `_extract_effective_date` các cách viết; `_extract_year`; `infer_metadata`; `discover_documents` (`~$`, `.doc` cạnh `.docx`) |
| `legal_parser.py` | 3 ca: một văn bản ngắn chuẩn, bảo toàn chữ, Điều dài không có Khoản | Điều dài có Khoản và Điểm, văn bản sửa đổi, Mục/Phần, phụ lục và chữ ký, "1)", "Chương trình", `12đ`, đoạn dài không có ". ", ổn định `chunk_id` |
| `chunker.py` | Không có | Mã thoát, không ghi đè khi lỗi, thư mục rỗng |
| `indexer.py` | Cache theo checksum (phần được test tốt nhất) | `build_retrieval_text` với nội dung rỗng; embedder trả sai số vector |
| File test | — | `unittest.main()` đặt trước `VectorCacheTests` nên chạy trực tiếp sẽ bỏ qua lớp này; import kéo `python-docx` làm cả test parser thuần không chạy được khi thiếu gói |

Bộ v2 phải có test offline cho bộ đọc và bộ làm sạch ngay từ đầu (T004 sinh docx tổng hợp), không dựa vào dữ liệu thật.

## Giữ lại cho v2

- Bất biến bảo toàn chữ (nối các chunk lại ra đúng văn bản đã làm sạch) và test của nó.
- Cách tách phần mở đầu và gộp tiêu đề Chương/Mục vào Điều đứng sau (`_group_by_article`, kèm docstring).
- `clean_text`, sau khi bỏ BOM/zero-width và thống nhất định nghĩa dòng với parser.
- `indexer.index_chunks` (tiêm phụ thuộc, dễ test), cache theo checksum và test của nó; bỏ nhánh tin cache cũ, thêm tên
  model và số chiều vào checksum.
- Gọi `soffice --headless` trong thư mục tạm để chuyển `.doc` (thêm `timeout`, profile riêng).
- Ý tưởng cắt theo Điều rồi Khoản; phần cắt tiếp khi vẫn quá dài đổi từ cửa sổ ký tự sang chia theo ngữ nghĩa
  ([parser-v2-plan.md](parser-v2-plan.md) mục 3).
