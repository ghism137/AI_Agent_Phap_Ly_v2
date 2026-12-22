# Đánh giá parser v1 trên dữ liệu sẵn có (22/12/2026)

Mục đích: quyết định giữ hay thay `be/ingestion/legal_parser.py` (v1) trước khi làm T009–T012, trong lúc chờ người tải
bên ngoài. Chỉ đọc, không sửa code v1.

## Phạm vi đo

- 82 file docx: 80 file `dung` trong `Data/Data_Raw_n_Processing/danh_gia_raw.csv` (37 toàn văn, 44 biểu mẫu,
  1 hợp nhất) và 2 file trong `Data/nhap/` (DD-43, HN-44).
- Không đo được bằng v1: 27 PDF `dung` (công báo), 3 HTML, 10 ZIP. Loader v1 chỉ đọc `.docx`/`.doc`.
- Cách đọc giống v1: `loader._read_docx` (python-docx) → `cleaner.clean_text` → `parse_structure` / `_chunk_segments`.

## Kết quả

Không file nào lỗi khi đọc. Văn bản luật thông thường tách đúng (vd NĐ 283/2026: 68 Điều; VBHN 18/VBHN-VPQH BLLĐ: 220 Điều liên tục). Lỗi tập trung ở các trường hợp dưới đây, trên 37 văn bản toàn văn (4.617 chunk):

| Lỗi | Số văn bản | Ảnh hưởng |
|---|---|---|
| Phụ lục chứa mẫu quyết định có "Điều 1., Điều 2." bị nhận là Điều của văn bản chính (vd NĐ 88/2020: 15 dòng Điều trùng số) | 7 | `locator`/`chunk_id` trùng, nội dung biểu mẫu lẫn vào Điều thật |
| Khoản không tăng liên tục trong một Điều: 328 lần, phần lớn do lỗi ở trên (246), số trong bảng/mục lục (58), văn bản sửa đổi (24) | 18 | FR-008 sẽ chặn nhầm hoặc không phát hiện |
| Văn bản sửa đổi: khoản/điểm trong phần trích dẫn “…” bị nhận là khoản của Điều sửa đổi (vd NĐ 17/2025: khoản 4 → 21 → 9 → 22) | 5 | Locator sai, câu trích của B3 không khớp |
| Chunk cuối dính "Nơi nhận", chữ ký, có khi cả Phụ lục | 17 (3 dính Phụ lục) | Rác trong Điều cuối |
| Điều quá dài bị cắt theo cửa sổ 2.000 ký tự, không theo Khoản/Điểm | 22 (83 chunk) | Vi phạm FR-006 |
| Chunk dưới 80 ký tự (530 cấp Khoản, 150 cấp Điều) | — | Nhiều chunk chỉ có một dòng, khó truy xuất (FR-005) |
| Số Điều do Word tự đánh (`w:numPr`), python-docx không đọc ra: Luật 84/2015 nhận được 0 Điều | 1 | Mất cả văn bản (đúng như research R3 dự báo) |
| Án lệ (DD-43) không có cấu trúc Điều: 0 Điều, 1 chunk lớn | 1 | Cần cách chunk riêng cho án lệ |

Biểu mẫu (44 file): 36 file không có Điều, 33 file có bảng. v1 coi cả file là phần mở đầu; biểu mẫu đã có luồng riêng
(`be/forms/`), không cần parser luật.

Thiếu theo chuẩn chunk v2 (FR-002): không có `article_title`, `locator`, `parent_chunk_id`, `has_table`, `content_hash`;
không có Phần/Mục; không đọc chú thích Word (trong mẫu chỉ 1 file có, nhưng VBHN tải từ cổng hay dùng chú thích dạng chữ).

## Kết luận

- **Không dùng lại `legal_parser.py` cho v2.** Giữ nguyên cho collection `legal_chunks` cũ (FR-009), như plan đã định.
- **Dùng lại:** bốn regex `CHAPTER_RE`, `ARTICLE_RE`, `CLAUSE_RE`, `POINT_RE`, cách gộp tiêu đề Chương vào Điều sau đó,
  cách tách phần mở đầu (quốc hiệu, căn cứ) thành chunk riêng, `clean_text`.
- **`be/intake/structure.py` (T010) cần thêm so với v1:**
  1. Dừng cây Điều khi gặp "Nơi nhận" / khối chữ ký / tiêu đề PHỤ LỤC; phụ lục và mẫu kèm theo thành nút riêng, không đánh số Điều.
  2. Bỏ qua dòng nằm trong trích dẫn “…” của văn bản sửa đổi: phần trích thuộc khoản sửa đổi, không mở Khoản/Điểm mới.
  3. Kiểm số tăng liên tục (FR-008) sau khi đã làm 1–2; vi phạm còn lại thì chặn kèm lý do.
  4. Đọc số tự đánh của Word (`numbering.xml`, research R3) trước khi tách.
  5. Tách Điều dài theo Khoản rồi Điểm, chỉ cắt theo câu khi một Điểm vẫn quá dài.
  6. Án lệ: chunk theo đoạn có tiêu đề ("Khái quát nội dung", "Nội dung án lệ", ...) thay vì Điều.
- **Bộ thử cho T010:** NĐ 88/2020 (phụ lục có mẫu), NĐ 17/2025 (sửa đổi), Luật 84/2015 (Word tự đánh số),
  NĐ 283/2026 và VBHN 18/VBHN-VPQH BLLĐ (v1 tách đúng 68 và 220 Điều, dùng làm mốc không được kém đi), án lệ 04/2016.

## Review code (22/12/2026)

Hai reviewer độc lập qua Antigravity, chỉ đọc code, cùng một phiếu giao việc: Gemini 4 Carbon High và Claude Sonnet 5.5
High (thay GPT vì Antigravity không có GPT; ngoại lệ được chủ dự án cho phép với quy tắc "chỉ Gemini trong
Antigravity"). Bản đầy đủ: `.handoff/review/parser-v1-*.md` trong worktree (không commit). Cả hai không chạy được test
(máy thiếu `python-docx`); điều phối viên đã chạy lại 10 lỗi dưới đây và cả 10 tái hiện được.

| File | Logic (Sonnet / Gemini) | Chất lượng code (Sonnet / Gemini) | Kết luận |
|---|---|---|---|
| `loader.py` | 4 / 3 | 5 / 5 | Viết lại |
| `legal_parser.py` | 4 / 4 | 6 / 6.5 | Viết lại phần tách cấu trúc |
| `chunker.py` | 6 / 5.5 | 6 / 6.5 | Sonnet: sửa nhỏ; Gemini: viết lại cho v2 |
| `indexer.py` | 7 / 6 | 6 / 7.5 | Giữ, sửa nhỏ |
| `cleaner.py` | 8 / 7 | 8 / 8 | Giữ, sửa nhỏ |

Lỗi đã chạy lại và xác nhận:

1. `point` của chunk luôn rỗng: không bao giờ tách tới Điểm; Khoản dài bị cắt theo ký tự (Gemini).
2. Điều dài hơn 2.000 ký tự sinh một chunk chỉ có dòng tiêu đề (vd 26 ký tự); các chunk Khoản sau mất tên Điều (Gemini).
3. Đoạn dài chỉ ngăn bằng `;` bị cắt thành mảnh 1 hoặc 3 ký tự (`_split_long_segment`) (cả hai).
4. "Điều 12đ" thành "Điều 12" (`ARTICLE_RE` thiếu `đ`) (Gemini).
5. Dòng "Chương trình …" thành tiêu đề Chương; phần sau của Điều mất nhãn, bị ghép sang Điều sau (cả hai).
6. "1)", "2)" dưới một Điểm thành Khoản 1, Khoản 2 (cả hai).
7. Câu "Điều 15 của Nghị định này …" ở đầu dòng thành Điều mới (cả hai).
8. "có hiệu lực thi hành từ ngày …" không khớp mẫu ngày hiệu lực ("kể từ ngày" thì khớp) (cả hai).
9. `LAW_PAYLOAD_KEYS` (`be/retrieval/qdrant_store.py`) không có `effective_date`, `document_role`, `related_documents`,
   `source_path`, `start_offset`, `end_offset` (Gemini).
10. `status = "in_force"` gán cứng cho mọi văn bản và được đưa vào văn bản embedding (cả hai).

Chưa chạy lại nhưng rõ từ code: `chunk_id` phụ thuộc đường dẫn tuyệt đối và số thứ tự; `chunker.py` ghi đè đầu ra
khi có lỗi và ghi `[]` mà vẫn thoát 0; cache vector tin file cũ chỉ theo số lượng; ô gộp bảng lặp chữ, khối `w:sdt`
bị bỏ im lặng; không lọc file khóa `~$*.docx`; `cleaner.py` không xử lý BOM/zero-width và định nghĩa dòng khác parser;
test: 3 ca parser, không test cleaner/loader, `unittest.main()` đặt trước `VectorCacheTests`.

Đáng chép sang v2: bất biến bảo toàn chữ và test của nó; cách tách phần mở đầu và gộp tiêu đề Chương vào Điều sau;
`clean_text` (sau khi sửa); `index_chunks` (thiết kế tiêm phụ thuộc) cùng cache theo checksum và test (bỏ nhánh tin
cache cũ, thêm model và số chiều vào checksum); cách gọi `soffice` trong thư mục tạm (thêm `timeout`).
