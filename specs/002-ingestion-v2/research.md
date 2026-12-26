# Research: 002-ingestion-v2

Phase 0 của `/speckit-plan`. Mỗi mục: quyết định, lý do, phương án đã xét. Code hiện có được đọc ở `be/ingestion/`
(`loader.py`, `legal_parser.py`, `indexer.py`) và `be/retrieval/` (`retriever.py`, `qdrant_store.py`).

## R1. Chỗ đặt code: gói mới `be/intake/` cho B1–B5, v2 cạnh v1 trong `be/ingestion/`

- **Quyết định**: B1, B2, B4, B5 nằm trong gói mới `be/intake/` (CLI `python -m intake`). Ingestion v2 là các module mới
  trong `be/ingestion/` (`v2_*.py`) cạnh code v1; code v1 và collection `legal_chunks` giữ nguyên để so sánh.
- **Lý do**: B1–B5 là việc dữ liệu (offline, chạy trên máy dev), khác vòng đời với ingestion vào Qdrant (chạy trên VM).
  Constitution VIII: không đập code v1; spec 002 edge case: collection cũ giữ nguyên.
- **Đã xét**: sửa thẳng `loader.py`/`legal_parser.py` (mất baseline để so; v1 suy metadata từ thư mục, gán
  `status = in_force` cứng, trái FR-001); gói riêng ngoài `be/` (CI chỉ chạy test trong `be/`).

## R2. Một bộ tách cấu trúc dùng chung cho B2 và ingestion v2

- **Quyết định**: gói `be/intake/structure/` (hàm vào: `parse_text`; chia file theo thể loại để mỗi file dưới 300 dòng) tách Phần/Chương/Mục/Điều/Khoản/Điểm, kiểm số tăng liên tục (FR-008), sinh
  `locator` theo spec 001. B2 dùng để ghi `structure.json`; ingestion v2 gọi lại cùng hàm trên file đã duyệt (xác định,
  nên ra cùng kết quả) thay vì đọc `xu_ly/` (thư mục tạm, không commit).
- **Lý do**: hai bộ tách khác nhau thì `locator` của quan hệ (B3/B4) và `chunk_id` (ingestion) có thể lệch nhau.
- **Đã xét**: giữ `legal_parser.py` cho ingestion v2 (không sinh `locator`, không tách chú thích, tách theo cửa sổ ký tự
  khi quá dài). Các regex `CHAPTER_RE`, `ARTICLE_RE`, `CLAUSE_RE`, `POINT_RE` của v1 được chép sang làm điểm khởi đầu.

## R3. Đọc docx bằng thư viện chuẩn, tự xử lý chú thích và bảng

- **Quyết định**: `docx_text.py` đọc `word/document.xml` và `word/footnotes.xml` bằng `zipfile` + `xml.etree`.
  Đoạn văn theo thứ tự thân văn bản; bảng → bảng Markdown (FR-020 spec 001); `w:footnoteReference` → dấu `[^n]` tạm trong
  `text.md`, nội dung chú thích ghi riêng. Chú thích kiểu chữ thường (số mũ `[1]` và khối chú thích cuối văn bản, hay gặp
  ở VBHN tải từ cổng) được nhận bằng mẫu và đánh dấu như trên.
  Ảnh, biểu đồ, sơ đồ không đọc được thành chữ: ghi vị trí trong `text.md`, không chèn ký hiệu vào chữ (FR-033).
  Số tự đánh của Word (`w:numPr` trỏ tới `word/numbering.xml`: `lvlText` như `"Điều %1."`, `start` và ghi đè `w:lvlOverride/w:startOverride` theo `numId`) được tính lại và chèn vào đầu đoạn, vì chữ trong docx không chứa số Điều/Khoản/Điểm đó.
- **Lý do**: `python-docx` không đọc chú thích và không giữ vị trí dấu chú thích trong run; `text.md` phải là bản chữ
  duy nhất mà B3 chép câu trích và B4 đối chiếu (R7), nên cần kiểm soát từng ký tự.
- **Đã xét**: `python-docx` (đang có trong requirements; dùng cho v1, không bỏ); pandoc (không có trên máy dev, không
  có trong CI); `docx2python` (thêm phụ thuộc, khó kiểm soát định dạng chú thích).
- **Rủi ro**: chú thích chữ thường có nhiều biến thể; lô thử 5 văn bản (quickstart, bước 4) là nơi chốt mẫu.

## R4. `.doc` → `.docx`: LibreOffice nếu có, không thì dừng

- **Quyết định**: B1 gọi `soffice --headless --convert-to docx` vào `xu_ly/{id}/`, file gốc giữ nguyên trong inbox. Không có
  `soffice`: văn bản dừng ở B1, lỗi hướng dẫn mở bằng Word và lưu thành `.docx` vào inbox.
- **Lý do**: giữ cách v1 (`loader._convert_doc_text`) đã chạy; dữ liệu ít file `.doc`; fail-closed (constitution V).
- **Đã xét**: điều khiển Word qua COM (chỉ Windows, thêm đường code khó test trên CI Ubuntu).
- **Chủ dự án chốt (2026-12-22)**: giữ quyết định này; cài LibreOffice trên máy dev; không viết đường chuyển qua Word COM
  (thêm `pywin32`, Word chạy nền dễ treo vì hộp thoại, không chạy được trên VM Linux). Kho hiện có 9 file `.doc` (8 biểu mẫu).

## R5. PDF có lớp chữ: `pypdf`, ngưỡng ký tự

- **Quyết định**: thêm `pypdf` (thuần Python, giấy phép BSD). PDF có lớp chữ khi trung bình ≥ 200 ký tự chữ/trang và
  ≥ 1% ký tự có dấu tiếng Việt (lọc PDF mã hóa font hỏng). Có: trích bằng code, `text_source = pdf_text`. Không: dừng ở
  B1 với cờ `ocr` (spec 009). Không OCR PDF có lớp chữ dùng được (spec 001 FR-012).
  Ngưỡng trên chỉ là phép đo của code; quyết định cuối theo FR-025: `scan_co_chu` và `loi_font` có thể vượt ngưỡng nhưng vẫn phải OCR.
- **Làm sạch chữ từ PDF** (chủ dự án chốt 2026-12-25). Chỉ được làm năm việc, ngoài ra không thêm, bớt hay sửa chữ nào:
  - bỏ dòng đầu trang, chân trang (ví dụ "CÔNG BÁO/Số …/Ngày …") và số trang. Dòng chỉ bị bỏ khi nằm ở mép trang **và** khớp mẫu đầu
    trang công báo, là số trang, hoặc lặp lại ở nhiều trang;
  - nối dòng bị ngắt giữa câu; không nối vào trước dòng mở một Phần, Chương, Mục, Điều, Khoản, điểm hay hàng của bảng;
  - chuẩn hóa NFC và khoảng trắng;
  - tách chú thích chân trang của văn bản hợp nhất sang `footnotes`, để lại dấu `[^n]` ở chỗ đánh số trong thân. Chỉ tách khi đoạn chữ nhỏ hơn
    cỡ chữ thân, nằm dưới mọi dòng thân của trang và mở đầu bằng số nhỏ hơn nữa, số tăng liên tục. Chú thích riêng của biểu mẫu đánh số lại từ 1 thì
    để nguyên. Lý do: chú thích lẫn vào thân làm sai số Khoản, và chữ của văn bản khác thành nội dung của Điều;
  - đặt lại hộp chữ theo tọa độ khi thư viện trả nó về cuối trang mà chỗ của nó ở phía trên đang trống; ghi cảnh báo `text_box_moved:<trang>`.
    Lý do: tên văn bản nằm trong hộp chữ rơi vào giữa một Điều.

  Mọi dòng bị bỏ được ghi vào `structure.json` (`removed_lines`: trang, chữ, lý do). Kiểm bằng code: chữ pypdf trích ra = `text.md` +
  `removed_lines` + `footnotes` khi không tính khoảng trắng và dấu `[^n]`; lệch thì dừng văn bản.
- **Bảng trong PDF** (chủ dự án chốt 2026-12-25): chữ trích ra mất cột, mất ô trống, có khi mất quan hệ với hàng tiêu đề, nên một con số có thể bị đọc
  sang cột khác. Không dựng lại bảng bằng suy đoán. Văn bản có bảng mang cảnh báo `pdf_table_raw`; B4 đưa vào hàng đợi duyệt để người duyệt so với bản PDF.
- **Đã xét**: PyMuPDF (giấy phép AGPL, không hợp với repo public dùng làm CV); `pdfminer.six` (chậm hơn, API rườm rà).

## R6. Trang nguồn đã lưu: chữ hiển thị bằng `html.parser`

- **Phạm vi**: chỉ chạy khi có bản lưu trang nguồn; bản lưu không bắt buộc từ 2026-12-23 (spec 001 FR-013).
- **Quyết định**: `html_text.py` bỏ `script`/`style`, lấy chữ hiển thị, chuẩn hóa như R7; đọc thêm dòng
  `<!-- saved from url=(…)… -->` mà trình duyệt chèn khi lưu trang (để B4 so với `source_url` của danh mục). Nhãn
  "Tình trạng hiệu lực", "Ngày có hiệu lực", "Ngày hết hiệu lực" đọc bằng bảng nhãn theo `source_site` (nhỏ, trong
  code), chỉ để đối chiếu với đề xuất B3, không thay B3.
- **Đã xét**: BeautifulSoup (thêm phụ thuộc, không cần); bóc trang theo cấu trúc DOM của từng cổng (dễ vỡ khi cổng đổi giao diện).

## R7. Đối chiếu câu trích

- **Quyết định**: chuẩn hóa = Unicode NFC, thay mọi khoảng trắng liên tiếp (kể cả xuống dòng, NBSP) bằng một dấu cách,
  bỏ dấu chú thích `[^n]`; phân biệt hoa/thường. Câu trích phải là chuỗi con của bản đã chuẩn hóa của `text.md` (với file
  văn bản) hoặc chữ hiển thị (với `__nguon*.html`). Giá trị khớp câu trích: ngày đọc bằng mẫu
  `ngày D tháng M năm YYYY` và `D/M/YYYY`, đúng một ngày trong câu hoặc ngày đứng ngay sau cụm "hiệu lực"; số hiệu: có
  mặt nguyên văn trong câu (so sau khi chuẩn hóa `Đ`/`D` không phân biệt). Luật quan hệ: spec 002 FR-016.
- **Lý do**: spec 001 FR-015; xác định, không cần model.
- **Đã xét**: so mờ (fuzzy) theo tỷ lệ giống nhau: cho qua câu trích bị agent sửa chữ, trái mục đích "nguyên văn".

## R8. Kiểm schema: thêm `jsonschema`

- **Quyết định**: thêm `jsonschema` (draft 2020-12, kèm `referencing`). `schemas.py` nạp mọi file trong
  `specs/001-data-contract/contracts/` và `specs/002-ingestion-v2/contracts/` qua một registry theo `$id`.
- **Lý do**: spec 001 FR-021: schema là nguồn kiểm tra duy nhất, không chép luật vào code. 22 ca thử của spec 001 đã chạy
  bằng thư viện này.
- **Đã xét**: tự viết kiểm tra (chép luật vào code, trái FR-021); `fastjsonschema` (hỗ trợ `$ref` chéo file kém).

## R9. Chạy lại an toàn và xác định (FR-018)

- **Quyết định**: mọi file ra ghi tạm rồi `os.replace`; JSON ghi `sort_keys`, `ensure_ascii=False`, xuống dòng `\n`;
  không ghi giờ chạy vào file kết quả (nhật ký chạy in ra stderr). `retrieved_at` lấy từ thời điểm sửa của file
  văn bản trong `nhap/`. Bước sau chỉ chạy khi đầu vào của nó đổi: mỗi file ra ghi `inputs_sha256` của đầu vào; trùng thì bỏ qua.
  Bản trùng: cùng `file_sha256` với một văn bản đã nhận → B1 ghi cờ `duplicate_of`, không chép file. Trùng `doc_id` nhưng khác file: data-model §12.
- **Đã xét**: chạy lại toàn bộ mỗi lần (vẫn đúng nhưng ghi đè `proposed.*` không cần thiết khi B1/B2 không đổi; B3 tốn
  công người).

## R10. Nơi để dữ liệu (#17, chủ dự án chốt 2026-12-21: ngoài repo)

- **Quyết định**: mọi dữ liệu nằm ngoài repo, trong thư mục `Data/` cạnh repo, chia theo việc (chủ dự án duyệt
  2026-12-21; không chia theo phiên bản cũ/mới): `danh_muc/` (catalog, members), `nhap/{nhom}/` (người tải thả file, tên bắt đầu bằng mã),
  `xu_ly/{id}/` (file trung gian B1–B4), `van_ban/` (B5 ghi: văn bản đã duyệt, `.meta.json`, `manifest.jsonl`,
  `relations.jsonl`, `contract_requirements.json`), `bieu_mau/` (biểu mẫu). Code tìm qua `be/data_paths.py` (`DATA_ROOT`;
  `catalog_dir()`, `inbox_dir()`, `work_dir()`, `docs_dir()`, `forms_dir()`); không thấy thư mục thì dừng với lỗi rõ
  ràng. `.gitignore` chặn các tên thư mục này ở gốc repo. Test chỉ dùng cây `Data/` tạm sinh trong test.
- **Lý do**: repo public không chứa văn bản và dữ liệu chưa duyệt; dữ liệu không phình lịch sử git.
- **Hệ quả**: lịch sử thay đổi của danh mục và manifest không nằm trong git của repo. Muốn có lịch sử thì `git init` riêng
  trong `Data/` (repo riêng tư) hoặc đồng bộ lên Drive; việc này ngoài code.
- `doc_type` để chọn thư mục: B1 suy từ đuôi số hiệu (`NĐ-CP` → `nghi_dinh`, `TT-…` → `thong_tu`, `TTLT-…` →
  `thong_tu_lien_tich`, `QĐ-TTg` → `quyet_dinh_ttg`, `NQ-HĐTP` → `nghi_quyet_hdtp`, `VBHN-…` → `vbhn`); số hiệu `…/QH..`
  hoặc `…/UBTVQH..` đọc thêm dòng tên loại ở đầu văn bản (`LUẬT`, `BỘ LUẬT`, `NGHỊ QUYẾT`, `HIẾN PHÁP`). Không xác định
  được: dừng ở B1. B4 gắn cờ khi `doc_type` của B3 khác B1; B5 chuyển thư mục nếu người duyệt sửa.

## R11. B5 là CLI, không có giao diện web

- **Quyết định**: `python -m intake review <id>` in các mục bị gắn cờ; người duyệt điền `xu_ly/{id}/review.json` (chấp
  nhận, sửa giá trị kèm câu trích mới `method = human`, hoặc bỏ); `python -m intake approve <id> --by <tên>` chạy lại B4 trên
  kết quả đã sửa, chỉ ghi khi không còn lỗi chặn. Từ chối khi `--by` bằng `assignee` của dòng danh mục
  (spec 002 FR-017); không đối chiếu danh sách thành viên (spec 001 FR-019). Mục `structure_error` chỉ nhận `accept` kèm `note`, vì `note` là lời giải
  thích được chép vào meta (FR-008, chủ dự án chốt 2026-12-25).
- **Lý do**: khoảng 190 văn bản cho lao động và `chung`, 2–3 người duyệt; constitution VIII (đơn giản trước).
- **Đã xét**: trang duyệt trong `fe/` (tốn công, để sau nếu số văn bản tăng); sửa thẳng `.meta.json` (mất dấu ai sửa gì).

## R12. Hiệu lực cấp chunk từ quan hệ đã duyệt

- **Hiệu lực riêng trong chính văn bản** (FR-031, chủ dự án chốt 2026-12-25): trước khi áp quan hệ, chunk thuộc một vị trí trong
  `effective_exceptions` (hoặc vị trí con) lấy `valid_from` của mục đó, thay cho ngày chung, dù sớm hơn hay muộn hơn. Vị trí cụ thể
  hơn thắng (`d5k3` thắng `d5`). `status` của văn bản (R19) vẫn xét theo ngày chung.
- **Quyết định** (sửa 2026-12-25, chủ dự án chốt): chunk mang `valid_from`/`valid_to` của văn bản, rồi áp quan hệ đã duyệt:
  - **Đơn vị áp** là Khoản chứa `target_locator`; quan hệ nhắm vào cả Điều, hoặc Điều không có Khoản, thì là cả Điều; `target_locator` rỗng
    thì là cả văn bản. Khoản đó là ranh giới bắt buộc (data-model §6), không nằm chung chunk với Khoản không bị sửa. Quan hệ nhắm vào một
    điểm thì cả Khoản nhận ngày, không cắt Khoản ra theo điểm; Khoản dài bị chia thì mọi mảnh nhận cùng ngày.
  - **VBHN đã gộp quan hệ** (`consolidates` là văn bản đích, `consolidated_through` có văn bản nguồn): `valid_from = effective_from`.
  - **Văn bản đích, và VBHN chưa gộp quan hệ**:
    - kho có VBHN đã gộp: `valid_to = effective_from − 1 ngày`, vì chữ mới đã có đủ trong VBHN đó;
    - kho chưa có, quan hệ `repeals`, `replaces`, `amends` nhắm trọn Khoản, Điều hoặc văn bản: `valid_to = effective_from − 1 ngày`;
    - kho chưa có, quan hệ `supplements`, hoặc quan hệ chỉ nhắm vào một điểm: không đặt `valid_to`, vì phần còn lại của Khoản vẫn áp dụng.
      Truy xuất trả kèm chunk của quy định sửa đổi (FR-004). Khi nhập VBHN đã gộp thì tính lại theo dòng đầu.
  - Vị trí được bổ sung mới (ví dụ Khoản 2a) không có trong văn bản đích: không đổi chunk nào của văn bản đích.
  - Nhiều quan hệ cùng Khoản: lấy ngày muộn nhất cho `valid_from`, sớm nhất cho `valid_to`; `valid_from > valid_to`
    thì chặn văn bản và báo.
  - Ghi `amended_by_ref` = các `relation_id` đã áp, kể cả khi không đặt `valid_to`.
- **Căn cứ sửa**: quy tắc cũ chỉ áp cho chunk trùng `target_locator` hoặc là con của nó. Đo trên VBHN LD-24b (154 chunk): 48 chunk có phần sửa đổi
  áp dụng từ 2027-03-01, quy tắc cũ bỏ sót 35 vì chunk gồm nhiều Khoản hoặc chỉ một điểm bị sửa; các chunk đó sẽ bị trả như đang áp dụng. Đứng riêng từng
  Khoản bị sửa: 202 chunk, số chunk dưới 250 ký tự từ 1 lên 36. Ảnh hưởng tới truy xuất chưa đo.
- **Lý do**: spec 002 edge case 1; constitution III. Văn bản gốc giữ nguyên văn (constitution IV), chỉ đổi khoảng hiệu lực.

## R13. Lọc `as_of` trong Qdrant

- **Quyết định**: payload lưu `valid_from`, `valid_to` dạng ngày RFC 3339, tạo payload index kiểu `datetime`. Bộ lọc:
  `must = [valid_from ≤ as_of, should(valid_to ≥ as_of, valid_to là null)]` bằng `DatetimeRange` và `IsNull` lồng trong
  `Filter`; nhãn `dang_hieu_luc`. Truy vấn thứ hai cùng câu hỏi, `must = [as_of < valid_from ≤ ngày hỏi + UPCOMING_MONTHS tháng]`
  (mặc định 12), lấy tối đa `UPCOMING_K` chunk, nhãn `sap_hieu_luc`; chỉ chạy khi `as_of` không trước ngày hỏi (chủ dự án chốt 2026-12-25, #93). Hai truy vấn riêng để quy định sắp tới không đẩy quy định hiện hành khỏi top-k.
  Nhãn tính lúc truy xuất theo `as_of`, không lưu trong kho. Bật bằng biến `AS_OF_FILTER=1` (mặc định tắt, constitution VIII); collection chọn bằng `QDRANT_COLLECTION`
  sẵn có (`legal_chunks_v2`).
- **Đã xét**: mốc cố định 2027-12-31 cho nhóm sắp hiệu lực (hỏi về năm 2020 thì mọi luật từ 2021 đều thành "sắp áp dụng", hỏi sau 2027 thì nhóm
  luôn rỗng); lọc sau khi lấy top-k (thiếu kết quả khi văn bản cũ chiếm hết top-k); ghi `valid_to = 9999-12-31` thay
  null (giá trị giả trong kho, trái constitution V).

## R14. VBHN và văn bản gốc không cùng chiếm top-k

- **Quyết định**: payload có `consolidates` (doc_id văn bản gốc nếu chunk thuộc VBHN). Sau khi lấy kết quả, nếu có chunk
  VBHN và chunk văn bản gốc ở **vị trí giao nhau** thì bỏ chunk văn bản gốc. Lấy dư `k + 5` để bù. Bỏ chunk sau khi lọc `as_of`, trong từng nhóm nhãn (R13); nhiều VBHN của cùng văn bản gốc thì lấy bản mới nhất có chunk đúng nhóm đó (data-model §12). Chọn theo `valid_from` cấp chunk, không so ngày ban hành của VBHN với `as_of` (chủ dự án chốt 2026-12-25, #93).
- **Vị trí giao nhau** (sửa 2026-12-26, chủ dự án duyệt; trước đó so `locator` trùng hệt): bỏ hậu tố `~{n}`, rồi hai locator trùng nhau, hoặc cái này
  chứa cái kia (`d36` và `d36k2`), hoặc hai khoảng có Khoản chung (`d36k2-k4` và `d36k3-k5`; `k2a` nằm giữa `k2` và `k3`). VBHN tách riêng
  từng Khoản bị sửa (R12) còn văn bản gốc thì không, nên cùng một quy định thường có locator khác nhau ở hai bên. Một hàm dùng chung cho R14, R15 và FR-035. Phần
  còn lại của chunk bị bỏ vẫn có, với câu chữ giống hệt, ở các chunk khác của VBHN.
- **Văn bản sửa đổi và VBHN đã gộp nó**: chunk của văn bản sửa đổi bị bỏ khi mọi quan hệ có `source_locator` giao với nó đều nằm trong `amended_by_ref` của các chunk VBHN
  trong kho, và ít nhất một chunk VBHN đó cùng nhóm nhãn đã có trong kết quả. VBHN có đủ chữ sau khi sửa, và `amended_by_ref` vẫn cho nêu tên văn bản sửa
  đổi. Điều khoản thi hành, chuyển tiếp của văn bản sửa đổi không ứng với quan hệ nào nên không bị bỏ.
- **Vì sao giữ nhiều VBHN**: VBHN mới có thể đã gộp phần sửa đổi chưa có hiệu lực. Chữ đang áp dụng của Điều bị sửa khi đó chỉ còn ở VBHN trước, nên phải có cả hai để nêu "đang áp dụng" và "sắp áp dụng".
- **Đã xét**: không đưa văn bản gốc vào index khi đã có VBHN (mất khả năng tra theo `as_of` trước ngày hợp nhất).

## R15. Thẻ `contract_types` (User Story 4)

- **Quyết định**: dữ liệu duyệt tay ở `Data/van_ban/contract_requirements.json` (danh sách `{contract_type, doc_id, locator}`),
  kiểm bằng schema trong `contracts/` (thêm `loai`, `muc_do`, `evidence`, `verified_by` ngày 2026-12-26, data-model §8); `doc_id` là văn bản gốc. Ingestion gắn thẻ vào chunk có `doc_id` hoặc `consolidates` bằng `doc_id` đó và ở vị trí giao nhau
  với `locator` (R14). Truy xuất theo loại hợp đồng là lọc payload, không qua embedding, rồi bỏ trùng theo R14.
- **Căn cứ sửa** (2026-12-26, chủ dự án duyệt): truy xuất ưu tiên VBHN, mà bảng chỉ ghi văn bản gốc (Điều 21 của `45_2019_QH14`). Gắn thẻ theo `doc_id` trùng hệt thì chunk
  VBHN không có thẻ, và checklist rỗng khi văn bản gốc bị bỏ vì trùng hoặc đã có `valid_to`.
- **Lý do**: spec 002 giả định: danh sách do chủ dự án duyệt; constitution II (quyết định ổn định nằm trong dữ liệu/code).

## R16. Phiên bản Python

- **Quyết định**: code chạy được trên 3.12 (constitution) và 3.14 (CI hiện tại): không dùng cú pháp mới hơn 3.12.
- **Ghi chú**: lệch giữa constitution (3.12) và CI (3.14) đã có từ trước, theo dõi ở #25.

## Không xử lý trong plan này

- OCR PDF scan: spec 009.

## R17. Chia theo ngữ nghĩa cho phần Nhận định của án lệ

- **Phạm vi** (chủ dự án chốt 2026-12-25): chỉ còn dùng cho Nhận định của án lệ, bản án (data-model §10). Điều dài của văn bản quy phạm chia theo
  cấu trúc (FR-006), vì số đo ở R20 không cho thấy cách này tốt hơn.
- **Quyết định**: data-model §6. Đơn vị gom là đoạn (rồi câu); ranh giới ở chỗ độ giống nghĩa giữa hai đơn vị kề nhau
  tụt dưới ngưỡng phân vị; giới hạn min/max ký tự; embedding BGE-M3 (đã dùng cho index); `segmenter` ghi model và tham số.
- **Lý do**: v1 cắt theo cửa sổ ký tự, sinh mảnh 1–3 ký tự và chunk chỉ có tiêu đề (`notes/parser-v1-review.md`); Nhận định là lập luận liền
  mạch, không có mốc cấu trúc. Chủ dự án chốt 2026-12-22.
- **Bảng và phụ lục dài** (chủ dự án chốt 2026-12-25): cắt giữa hai hàng, lặp hàng tiêu đề. Giữ nguyên bảng dài thành một chunk thì
  phần cuối bảng không tìm được, vì `be/embeddings/bge_m3.py` cắt đầu vào ở `max_length = 2048` token.
- **Đã xét**: cắt theo token cố định (lỗi v1).
- **Rủi ro**: phụ thuộc model lúc ingest, nên B1–B4 vẫn offline (FR-018), chia chunk chạy ở bước ingest; test dùng embedding
  giả.

## R18. Án lệ: cây cấu trúc và chia chunk theo vai trò

- **Quyết định**: data-model §10; danh mục và meta riêng (spec 001 FR-022 đến FR-025); collection riêng; truy xuất trả gói.
- **Lý do**: án lệ không có Điều/Khoản; chỉ Nội dung án lệ có giá trị áp dụng nhưng phải đọc cùng Nhận định và Quyết định
  của vụ gốc; vụ mới giống bề ngoài có thể xử khác khi yếu tố quyết định khác (chủ dự án, 2026-12-22). Phần giới thiệu và vụ
  án có mốc rõ nên chia theo cấu trúc rẻ và chắc; Nhận định là lập luận nên chia theo ngữ nghĩa; Quyết định và Nội dung án
  lệ ngắn, giữ nguyên.
- **Đã xét**: xếp án lệ chung kho với văn bản quy phạm theo lĩnh vực (cách cũ của catalog: lẫn với luật, trùng dòng
  DD-43/CH-56); chia mọi phần theo ngữ nghĩa (vô nghĩa với phần ngắn, đắt với phần vụ án có mốc sẵn).

## R19. Bộ đọc tự kết luận tình trạng hiệu lực (FR-026, FR-027)

- **Quyết định**: agent B3 chỉ trích điều khoản kèm câu trích; code B4 kết luận, tại mốc `STATUS_AS_OF` (mặc định là ngày muộn hơn giữa
  2027-01-01 và ngày chạy; ghi vào báo cáo để chạy lại ra cùng kết quả). Xét từ trên xuống, dừng ở dòng đầu tiên đúng:

  | Căn cứ đã kiểm câu trích | Kết luận |
  |---|---|
  | `repeals`/`replaces` nhắm vào cả văn bản, `effective_from` ≤ mốc | `het_hieu_luc_toan_bo`, `valid_to = effective_from − 1 ngày` |
  | `valid_from` của chính văn bản > mốc | `chua_co_hieu_luc` |
  | `repeals`/`replaces`/`amends` nhắm vào Điều/Khoản cụ thể, `effective_from` ≤ mốc | `het_hieu_luc_mot_phan` |
  | Trang nguồn đã lưu ghi tình trạng hiệu lực | Theo trang; hết hiệu lực toàn bộ thì lấy cả ngày hết làm `valid_to`, trang không ghi ngày thì B4 báo `missing_required` |
  | Danh mục ghi `chua_co_hieu_luc` nhưng `valid_from` ≤ mốc | `con_hieu_luc` |
  | Không có căn cứ nào ở trên | Không kết luận, giữ danh mục |

- Trang nguồn đã lưu trái với quan hệ đã kiểm: không kết luận, cờ `status_conflict` mức `block`.
- VBHN: quan hệ sửa đổi đã gộp (`consolidated_through`) không làm VBHN hết hiệu lực một phần; chỉ xét văn bản sửa đổi sau đó.
- VBHN: `valid_from` là ngày của văn bản gốc ghi ở phần mở đầu (spec 001 FR-031), nên VBHN đã gộp phần sửa đổi chưa có hiệu lực không vì thế mà thành
  `chua_co_hieu_luc`; chỉ các Khoản bị sửa mang ngày muộn hơn (R12).
- **`provenance.status`**: `method = file_text`, câu trích và `evidence_file` là văn bản chứa điều khoản, có thể là văn bản khác với văn
  bản đang xét.
- **Lý do**: danh mục ghi tay từ kết quả tìm kiếm nên dễ cũ; điều khoản thi hành là căn cứ gốc và kiểm được bằng máy. Constitution II:
  LLM trích, code kết luận.
- **Giới hạn**: chỉ phát hiện văn bản bị thay khi văn bản thay thế đã có trong kho. Phần còn lại thuộc spec 008 (tra web).
- **Đã xét**: để LLM đọc rồi tự kết luận `status` (không ổn định, không kiểm được); coi "không thấy câu bãi bỏ" là còn hiệu lực (sai với
  văn bản có bản thay thế chưa tải).

## R20. Tìm quy tắc ranh giới cho văn bản luật Việt Nam

- **Quyết định** (chủ dự án chốt 2026-12-25): agent đọc văn bản để **tìm ra quy tắc**, code **áp dụng** quy tắc. Không gọi LLM khi tách cấu
  trúc hay chia chunk (FR-014, FR-018); cùng đầu vào phải cho cùng ranh giới (FR-006).
- **Cách làm**:
  1. Agent đọc một văn bản, đánh dấu chỗ nên cắt và không nên cắt, mỗi chỗ kèm locator và lý do.
  2. Chủ dự án xem và sửa các chỗ đánh dấu.
  3. Agent rút thành bảng quy tắc, thử trên 3–4 văn bản khác loại (luật, nghị định, thông tư có bảng); ghi chỗ quy tắc sai.
  4. So ba cách trên các Điều dài hơn `CHUNK_MAX_CHARS`: theo Khoản, theo ngữ nghĩa (R17), theo quy tắc mới. Đo như SC-007.
- **Giả thuyết cần kiểm**: câu dẫn "trong các trường hợp sau đây:" đi cùng các điểm bên dưới; "trừ trường hợp …" không tách khỏi quy định
  mà nó loại trừ; ở Điều giải thích từ ngữ, mỗi Khoản đứng riêng được.
- **Kết quả** (chủ dự án chốt 2026-12-25): dùng quy tắc theo cấu trúc, `CHUNK_MAX_CHARS` 2000 (FR-006, data-model §6). Đo trên 9 bản chữ lao động,
  51 câu hỏi, BGE-M3, bốn ngưỡng 1000, 1500, 2000, 3000. Ở ngưỡng 2000:

  | | Gom Khoản tới ngưỡng | Ngữ nghĩa (R17) | Theo cấu trúc (đã chọn) |
  |---|---|---|---|
  | Top-5 đủ bằng chứng, dense | 43 | 43 | 46 |
  | Top-5 đủ bằng chứng, dense + sparse | 46 | 45 | 47 |
  | Hai văn bản không dùng để rút quy tắc, dense (16 câu) | 11 | 11 | 14 |
  | Độ dài trung bình của 5 chunk (ký tự, dense) | 6.476 | 6.302 | 5.624 |

  Chênh lệch 1–3 câu, chưa đủ để kết luận bằng thống kê; 16 câu của hai văn bản cuối do agent soạn, chủ dự án duyệt 2026-12-25. Lý do chọn còn là ranh
  giới sạch hơn, chunk ngắn hơn và không cần model khi chia. Ngưỡng 1000 tách nhiều điểm khỏi câu dẫn (60 chunk so với 10). Ghép
  thêm câu dẫn của Khoản vào chữ đem embed không giúp (chênh tối đa 1 câu) nên không làm. Còn phải đo lại trên cả kho theo SC-007.

  Đo thêm 16 câu hỏi ngắn, thiếu thông tin, cùng đáp án với 16 câu của hai văn bản cuối (agent soạn, chưa được duyệt), ngưỡng 2000:

  | Top-5 đủ bằng chứng, trên 16 câu | Gom Khoản | Ngữ nghĩa | Theo cấu trúc |
  |---|---|---|---|
  | Câu đủ ý, dense | 11 | 11 | 14 |
  | Câu ngắn, dense | 11 | 10 | 11 |
  | Câu đủ ý, dense + sparse | 12 | 11 | 14 |
  | Câu ngắn, dense + sparse | 11 | 13 | 10 |

  Với câu ngắn, cách theo cấu trúc không còn hơn. Vì vậy không dùng khả năng tìm kiếm làm lý do chọn; lý do là ranh giới sạch hơn, chunk ngắn
  hơn và không cần model khi chia. Khi đo SC-007 nên có cả câu đủ ý và câu ngắn.

  So hai model embedding trên cùng chunk, cùng câu hỏi (2026-12-25): BGE-M3 và `AITeamVN/Vietnamese_Embedding` (BGE-M3 huấn luyện thêm cho tiếng
  Việt, bản v1). Ngưỡng 2000. Phần sparse luôn của BGE-M3 vì Vietnamese_Embedding không có. Trong ngoặc: đủ bằng chứng ngay ở chunk đầu.

  | Top-5 đủ bằng chứng | Gom Khoản, BGE-M3 | Gom Khoản, Vietnamese | Theo cấu trúc, BGE-M3 | Theo cấu trúc, Vietnamese |
  |---|---|---|---|---|
  | 51 câu đủ ý, dense | 43 (27) | 50 (40) | 46 (32) | 50 (41) |
  | 51 câu đủ ý, dense + sparse | 46 (33) | 47 (40) | 47 (35) | 48 (43) |
  | 16 câu ngắn, dense | 11 (5) | 12 (9) | 11 (6) | 13 (10) |
  | 16 câu ngắn, dense + sparse | 11 (6) | 12 (7) | 10 (7) | 11 (8) |

  - Vietnamese_Embedding hơn ở câu đủ ý khi tìm bằng dense. Với câu ngắn chưa kết luận được: chênh 1–2 câu, có câu tụt từ hạng 1 xuống 30.
  - Trộn thêm sparse của BGE-M3 bằng RRF làm giảm top-5 của Vietnamese_Embedding. Nếu đổi model thì phải xem lại cách trộn.
  - Cách chia theo cấu trúc vẫn hợp với Vietnamese_Embedding: khi các chunk lấy về dài tổng cộng tối đa 1.000 ký tự, đủ bằng chứng ở 18/51 câu đủ ý và 8/16 câu ngắn, so với
    7/51 và 1/16 của cách gom Khoản. Một phần do chunk vốn ngắn hơn. Đổi model embedding không phải chia lại chunk.
  - Nguồn ngoài: trên ZaloLegalQA, bản v2 hơn BGE-M3 (P@1 86,2 so với 82,3), trên ALQAC thì bằng nhau (90,4)
    ([EACL 2026 Findings, bài 110, Bảng 14](https://aclanthology.org/2026.findings-eacl.110v2.pdf)); trên 15 bộ truy xuất dịch từ tiếng Anh, bản v1
    kém BGE-M3 (34,2 so với 39,8) ([VN-MTEB, Bảng 3](https://aclanthology.org/2026.findings-eacl.86)).

  Chưa đổi model: mới đo trên 9 bản chữ, chưa có reranker. Khuyến nghị so lại hai model khi đo SC-007 trên cả kho.
- **Dữ liệu**: bản đánh dấu nằm ở `Data/xu_ly/ranh_gioi/`, ngoài repo; repo chỉ ghi bảng quy tắc.
- **Đã xét**: để LLM chia từng văn bản lúc nhập (chạy lại ra kết quả khác, tốn phí, trái FR-014); chỉ dùng phương pháp chung đã công bố (chưa xét
  cách trình bày riêng của văn bản luật Việt Nam).

## R21. Trích viện dẫn (`cross_refs`) và liên kết giữa các văn bản

- **Quyết định** (chủ dự án chốt 2026-12-25): liên kết lấy từ câu chữ có sẵn trong luật, trích bằng code. Quan hệ giữa văn bản ở
  `relations.jsonl`; viện dẫn giữa các Điều ở `cross_refs`. Đây là phần dữ liệu cho truy xuất theo liên kết về sau.
- **Luật nối đích**:

  | Viện dẫn | Đích |
  |---|---|
  | "khoản 2 Điều này", "điểm a khoản này" | Cùng văn bản, locator suy từ vị trí của câu |
  | "Điều 36 của Bộ luật này", "Điều 5 Nghị định này" | Cùng văn bản, `d36`, `d5` |
  | "khoản 1 Điều 10 Nghị định số 145/2020/NĐ-CP" | `doc_id` theo số hiệu nếu có trong kho, `d10k1` |
  | "các điều 5, 6 và 7 của Luật này" | Ba mục, mỗi Điều một mục |
  | "từ Điều 5 đến Điều 8 …" | Một mục, `locator = null` (không tự trải khoảng) |
  | Chỉ nêu tên ("Bộ luật Lao động") mà văn bản không ghi số hiệu của tên đó | `doc_id = null`: một tên có thể ứng với nhiều đời luật |
  | "theo quy định của pháp luật" | Không ghi |

- Chỉ nhắc "Điều này", "khoản này" mà không chỉ sang chỗ khác thì không ghi. Trong phần trích “…” của văn bản sửa đổi, "Điều này", "Nghị định này" nói về
  văn bản bị sửa, nên `doc_id = null`. `locator` cùng văn bản MUST có trong cây cấu trúc; không có thì `null`.
- **Dùng ở đâu**: spec 004 FR-004 lấy `cross_refs` làm đầu vào cho `citation_links`, không trích lại. Chỗ này chỉ ghi đích chắc chắn; phần đoán ứng viên thuộc spec 004.
- **Đã xét**: GraphRAG đầy đủ, LLM tự rút thực thể và quan hệ (tốn, có thể tạo liên kết sai, trong khi luật đã ghi rõ viện dẫn); cơ sở dữ liệu đồ
  thị riêng (thêm một dịch vụ phải vận hành, chưa cần khi chỉ đi một bước).

## R22. Lọc lĩnh vực mềm (FR-011)

- **Quyết định** (#98, chủ dự án chốt 2026-12-25: cộng điểm, không loại lĩnh vực khác, luôn tìm nhóm dùng chung). Cách làm: trong mỗi nhóm nhãn
  hiệu lực (R13), lấy ứng viên bằng hai truy vấn cùng câu hỏi: một không lọc lĩnh vực, một chỉ lấy `domain = chung` (tối đa `COMMON_K`);
  gộp theo `chunk_id`, cộng `DOMAIN_BOOST` cho chunk thuộc lĩnh vực dự đoán, xếp lại rồi mới rerank. Điểm cộng chỉ ảnh hưởng việc chọn ứng viên,
  không đổi điểm của reranker, vì reranker đã đọc cả câu hỏi và nội dung chunk.
- **Tên lĩnh vực**: router v1 dùng `dan_su`, `hang_hai`, `hinh_su`, `lao_dong`, `to_tung_dan_su`, `to_tung_hinh_su`; kho v2 dùng `lao_dong`,
  `hon_nhan_gia_dinh`, `dat_dai`, `chung` (spec 001). Chỉ `lao_dong` trùng nhau, nên router phải đổi bộ ví dụ theo tên của spec 001 trước khi dùng với kho v2.
- **Đã xét**: giữ lọc cứng và chỉ bỏ lọc khi không có kết quả, như hiện nay (câu hỏi chạm hai lĩnh vực vẫn có kết quả ở một lĩnh vực nên không bao giờ
  được mở rộng); bỏ hẳn router (mất tín hiệu có ích khi kho lớn lên).
