# Kế hoạch parser v2: nhiều định dạng, nhiều thể loại (bản nháp 22/12/2026)

Bổ sung cho T009, T010, T012 của spec 002 (research R2–R6), dựa trên [đánh giá parser v1](parser-v1-eval.md). Chờ chủ
dự án duyệt; sau khi duyệt mới tách thành job trong `tasks.md`.

## 1. Vì sao viết lại, không sửa v1

- Lỗi của v1 nằm ở thiết kế: một vòng lặp theo dòng, bốn regex, không biết văn bản thuộc thể loại nào, không biết đâu là
  hết phần thân (Nơi nhận, chữ ký, phụ lục), không biết đâu là phần trích trong văn bản sửa đổi.
- Chất lượng code ở mức trung bình (chủ dự án chấm): hàm dài, trạng thái `nonlocal`, đọc docx qua python-docx nên mất
  số tự đánh và chú thích, không có lớp trung gian giữa "đọc file" và "tách cấu trúc".
- Giữ v1 nguyên cho collection `legal_chunks` (FR-009). Chỉ chép sang: bốn regex làm điểm khởi đầu, `clean_text`,
  cách gộp tiêu đề Chương vào Điều sau đó, cách tách phần mở đầu.

## 2. Đầu vào phải xử lý

Theo `catalog.csv` (265 dòng cần xử lý) và file 4 mục 3.

| Thể loại | Số dòng | Cấu trúc | Điểm khó |
|---|---|---|---|
| Văn bản quy phạm thường: Luật, Bộ luật, NĐ, TT, TTLT, NQ, QĐ | ~200 | Phần/Chương/Mục/Tiểu mục/Điều/Khoản/Điểm | Điều 10a, điểm đ; Phụ lục và mẫu kèm theo ở cuối; bảng |
| Văn bản sửa đổi (vai trò "Sửa đổi") | 32 | Điều 1 "Sửa đổi, bổ sung…" → khoản → phần trích “…” | Khoản, Điểm, cả "Điều N." nằm trong phần trích không phải của văn bản này |
| Văn bản hợp nhất (VBHN) | 38 | Như văn bản thường | Chú thích `[n]` ghi văn bản sửa đổi và ngày hiệu lực; "(được bãi bỏ)"; nguồn quan hệ cho B3 |
| Án lệ | 24 | Mục có tên: Nguồn án lệ, Vị trí nội dung án lệ, Khái quát nội dung, Quy định pháp luật liên quan, Từ khóa, NỘI DUNG VỤ ÁN, NHẬN ĐỊNH CỦA TÒA ÁN, QUYẾT ĐỊNH, NỘI DUNG ÁN LỆ | Không có Điều; có tên đương sự |
| Phụ lục, mẫu biểu (trong văn bản hoặc file riêng `pl01`, `mau01`) | — | Bảng, mẫu có "Điều 1., Điều 2." | Không được đánh số vào cây Điều của văn bản chính; mẫu đi luồng `be/forms/` |

| Định dạng | Xử lý |
|---|---|
| docx | Đọc XML trực tiếp (R3): đoạn, bảng → Markdown, chú thích Word, số tự đánh từ `numbering.xml` |
| doc | Chuyển sang docx (R4); máy không có LibreOffice thì dừng ở B1 kèm hướng dẫn |
| PDF có lớp chữ | `pypdf` (R5); bỏ đầu/chân trang công báo ("CÔNG BÁO/Số …/Ngày …"), số trang; nối dòng bị ngắt |
| PDF scan | Dừng ở B1 với cờ `ocr`, chờ spec 009 |
| HTML trang nguồn | Đọc metadata, hiệu lực, `saved from url` (R6); dùng được làm bản chữ (quyết 22/12), vd Luật Việc làm 74/2025 chỉ có HTML |
| zip | B1 giải nén vào `xu_ly/{id}/`, xử lý từng file bên trong |
| md (kho cũ) | Không nhận; đều đã đánh giá `bo` |

## 3. Kiến trúc

```
be/intake/
  readers/            # mỗi định dạng một file, cùng trả TextDoc
    docx_text.py      # T009 (+ numbering.xml)
    pdf_text.py       # pypdf, bỏ header/footer công báo
    doc_convert.py
  textdoc.py          # TextDoc: text NFC, khối (đoạn/bảng) có char_start/char_end, footnotes, text_source
  genre.py            # thể loại: từ catalog (doc_type, role) + dấu hiệu nội dung; lệch nhau thì chặn
  structure/
    common.py         # regex dùng chung, tách mở đầu / thân / kết (Nơi nhận, chữ ký) / phụ lục
    standard.py       # Phần → Điểm
    amending.py       # che phần trích “…” trước khi tách; ghi phần trích vào khoản sửa đổi
    consolidated.py   # standard + gắn chú thích [n] vào đơn vị
    precedent.py      # mục án lệ
    appendix.py       # phụ lục, mẫu: nút riêng, bảng giữ nguyên
  checks.py           # FR-008 số tăng liên tục, phủ hết ký tự, locator không trùng
```

Mỗi bộ tách là hàm thuần `TextDoc → list[Node]`, không trạng thái toàn cục, mỗi file dưới 300 dòng (AGENTS.md), có
kiểu dữ liệu rõ (dataclass), không nuốt lỗi: văn bản không tách được thì chặn kèm lý do. Chunker v2 (T012) chỉ đọc cây nút,
không biết định dạng file.

**Thay đổi schema cần duyệt:** `structure.schema.json` (`level`) và `locator` trong spec 001 chưa có chỗ cho án lệ. Đề xuất thêm
`level: "muc-an-le"` với nhãn mục cố định (`khai-quat`, `noi-dung-an-le`, `nhan-dinh`, `quyet-dinh`, `vu-an`, `nguon`),
locator dạng `m-noi-dung-an-le`. Chunk ưu tiên khi truy xuất: Khái quát + Nội dung án lệ; phần vụ án chỉ khi cần.

**Cách chia chunk (chủ dự án chốt 22/12):** giữ ý tưởng của v1 là cắt theo Điều rồi Khoản; Điều quá dài thì chia tiếp
bằng **chia theo ngữ nghĩa (semantic chunking)** thay cho cửa sổ ký tự/token như v1.

1. Đơn vị mặc định là Điều. Điều không quá `CHUNK_MAX_CHARS` (mặc định 2.000) là một chunk.
2. Điều quá dài: lấy các Khoản làm đơn vị nhỏ; Khoản nào một mình vẫn quá dài thì tách tiếp thành Điểm, Điểm vẫn quá dài
   thì thành câu. Ranh giới chỉ nằm giữa hai đơn vị, không cắt giữa câu; bảng dài chỉ cắt giữa hai hàng
   (data-model §6, chốt 25/12).
3. Gom các đơn vị liền kề thành chunk theo ngữ nghĩa: embedding từng đơn vị bằng BGE-M3 (đã có trong hệ thống), đặt ranh
   giới nơi độ tương đồng giữa hai đơn vị liền kề tụt mạnh (ngưỡng theo phân vị trong Điều), giữ mỗi chunk trong
   khoảng `CHUNK_MIN_CHARS`–`CHUNK_MAX_CHARS`; đơn vị quá ngắn gộp vào hàng xóm gần nghĩa hơn.
4. Mọi chunk con mang tên Điều (và Chương/Mục) trong metadata, ghép vào chữ lúc index, không chèn vào `content` (chốt 25/12); chunk gồm nhiều Khoản ghi khoảng
   (vd Khoản 2–4).
5. Ranh giới tính một lần lúc nhập, lưu cùng tên và phiên bản model embedding để chạy lại ra cùng kết quả; đổi model thì
   tính lại. Có test offline với embedding giả (vector cố định) để kiểm thuật toán gom, không cần model thật.

Cần sửa spec 002 khi tách job: `data-model.md` §6 (hiện ghi tách Điều → Khoản → Điểm), FR-006, T033.

**Bổ sung sau review code (22/12, xem [tổng hợp review](parser-v1-review.md)):**

- Không còn cắt theo cửa sổ ký tự; Điều dài chia theo ngữ nghĩa như trên.
- Nhãn Điều nhận cả chữ `đ` (`Điều 12đ`), dấu phân cách sau số Điều bắt buộc; dòng "Điều N của/được …" không mở Điều mới.
- "Chương" chỉ nhận khi theo sau là số La Mã hoặc số; "1)" dưới Điểm là ý con, không phải Khoản; "I.", "A." là đề mục, không phải Điểm.
- Mẫu ngày hiệu lực nhận cả "thi hành từ ngày", "kể từ ngày", "từ ngày"; ưu tiên câu trong Điều khoản thi hành.
- Không bao giờ cắt ra mảnh rỗng hoặc vài ký tự; định nghĩa "dòng" dùng chung giữa cleaner và parser; bỏ BOM, zero-width.
- `chunk_id = {doc_id}#{locator}` (FR-002), không dùng đường dẫn hay số thứ tự.

## 4. Kiểm chất lượng

- **Test trong repo (CI, không có dữ liệu thật):** docx tổng hợp sinh trong bộ nhớ (T004) cho từng thể loại: phụ lục có mẫu
  "Điều 1.", văn bản sửa đổi có phần trích, chú thích `[n]`, số tự đánh của Word, án lệ, bảng gộp ô.
- **Bộ chuẩn chạy trên máy (dữ liệu ngoài repo):** script so với kết quả kỳ vọng ghi tay của khoảng 12 văn bản: NĐ 88/2020
  (phụ lục có mẫu), NĐ 17/2025 (sửa đổi), Luật 84/2015 (Word tự đánh số), NĐ 283/2026 và VBHN 18/VBHN-VPQH (mốc v1 đã
  đúng: 68 và 220 Điều), án lệ 04/2016, một PDF công báo, một VBHN có chú thích, một TT có bảng. Kỳ vọng gồm: số Điều, danh
  sách locator, ranh giới phụ lục, số chú thích.
- **Chỉ số so với v1 (cùng 37 văn bản):** locator trùng 0 (v1: 7 văn bản), chunk cuối dính Nơi nhận 0 (v1: 17), cắt theo ký
  tự 0 (v1: 83 chunk), chunk chỉ có tiêu đề 0, 100% ký tự thuộc một nút, văn bản v1 tách đúng không được kém đi.
- **Chia theo ngữ nghĩa:** so với cắt theo Khoản đơn thuần trên các Điều dài của kho cũ, đo bằng eval truy xuất
  (`be/eval/run_retrieval.py`) trước khi bật mặc định.
- **Test offline bắt buộc cho bộ đọc và bộ làm sạch** ngay từ bước 1 (v1 không có test cho `cleaner.py` và `loader.py`).
- **Ca lỗi v1 là test mặc định của v2:** `be/tests/regressions/parser_v1_cases.json` (21 ca chạy được + 8 ca chờ module),
  chạy bằng `be/tests/test_parser_v1_regressions.py`. Ca nào chưa có hàm v2 thì skip kèm tên task; có hàm rồi thì phải
  qua. Đã chạy thử qua adapter trỏ về hàm v1: 19/21 ca v1 sai, 2 ca v1 qua đúng như dự kiến (E02 là ca đối chứng; C04 vì lỗi
  chunk_id của v1 nằm ở pipeline, không ở hàm chia). Không sửa ca cũ cho qua; lỗi mới thêm ca mới. Ca S04 (`Điều 12đ` → `d12dd`) cần sửa pattern
  locator trong `common.schema.json` trước.

## 5. Thứ tự làm (trong 1–2 tuần chờ tải)

| Bước | Việc | Phụ thuộc | Dùng dữ liệu |
|---|---|---|---|
| 1 | `TextDoc`, `docx_text.py` (T009 + numbering), test tổng hợp | T004 | Không |
| 2 | `structure/common.py`, `standard.py`, `appendix.py`, `checks.py`; bộ chuẩn chạy trên kho cũ | 1 | 37 văn bản kho cũ |
| 3 | `amending.py`, `consolidated.py` | 2 | Kho cũ (5 văn bản sửa đổi, VBHN BLLĐ) |
| 4 | `pdf_text.py`, `doc_convert.py`, zip ở B1 | 1, T001 | 27 PDF công báo kho cũ |
| 5 | `precedent.py` sau khi duyệt schema án lệ | duyệt mục 3 | DD-43 + án lệ người tải nộp |
| 6 | Chunker v2 (T012) theo cây nút, mỗi thể loại một quy tắc gộp/tách; chia theo ngữ nghĩa cho Điều dài | 2–5, BGE-M3 | Kho cũ |

Bước 1–3 không cần dữ liệu mới. Bước 5 cần thêm án lệ từ người tải để chốt mẫu.

## 6. Quyết định của chủ dự án (22/12/2026, đã đưa vào spec 001, 002)

1. Án lệ: loại tài liệu riêng, danh mục `an_le.csv`, meta `precedent`, cây cấu trúc và chia chunk theo vai trò, collection
   riêng, truy xuất trả gói; lấy toàn bộ án lệ dân sự (spec 001 FR-022 đến FR-025; spec 002 User Story 5, data-model §10).
2. Có dùng HTML. Lưu ý: người tải hiện chủ yếu gửi link, không lưu trang `.html`.
3. `.doc`: giữ R4 (LibreOffice), không dùng Word COM.
4. Tên đương sự trong án lệ: giữ như bản công bố; test chỉ dùng tên giả (spec 001 FR-025).
5. Locator chunk nhiều Khoản: dạng khoảng `d36k2-k4`; Điều 12đ → `d12dd` (`common.schema.json`).

## 7. Code thử trước khi duyệt spec, luật cho agent chạy vòng lặp (chủ dự án chốt 25/12/2026)

Code thử chạy theo spec 001, 002 khi còn Draft; code có thể phải sửa khi spec đổi. Phạm vi: văn bản quy phạm lao động (LD) có lớp chữ. Làm văn bản
thường trước, rồi văn bản sửa đổi và VBHN. Án lệ, bản án, giải đáp chưa làm. Chưa làm T025, T027, T057.

1. **Không sửa** `specs/`, schema, ca hồi quy cũ, đáp án, file chạy test. Cần sửa thì tách PR riêng cho chủ dự án xem.
2. **Được thêm ca mới**; đáp án lấy từ văn bản gốc và do người xác nhận. Không lấy kết quả của chính parser làm đáp án.
3. **0 ca bị bỏ qua** trong 17 ca `structure`, `chunk`, `clean` của `parser_v1_cases.json`. Đổi tên hàm làm ca tự skip cũng tính là trượt.
4. **Giữ riêng 4–5 văn bản LD** để chấm cuối; agent không được mở. Danh sách do chủ dự án giữ, không ghi vào repo.
5. **Không viết nhánh riêng cho một văn bản** (theo số hiệu, tên file, `doc_id`).
6. **Thấy spec sai:** dừng ca đó, ghi đề xuất gồm mã FR, văn bản, câu trích, cách sửa. Chủ dự án quyết.
7. **Ba vòng không tiến bộ** thì dừng và báo cáo.
8. Kết quả thử ghi vào thư mục tạm; không ghi `van_ban/`, `manifest.jsonl`, danh mục. Không đưa văn bản thật vào repo.
