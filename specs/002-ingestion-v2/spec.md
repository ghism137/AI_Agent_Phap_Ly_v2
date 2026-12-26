# Feature Specification: Ingestion v2 — hiệu lực, định danh, chunk có ngữ cảnh

**Feature Branch**: `002-ingestion-v2`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Sửa pipeline ingestion để đọc manifest v2: đưa hiệu lực (valid_from, valid_to, status) và định danh (tên chính thức, số hiệu, source_url) vào từng chunk và payload Qdrant; đưa tiêu đề Điều vào nội dung chunk, gộp chunk chỉ có tiêu đề; tách đến cấp điểm; giữ bảng; khử trùng lặp; lọc truy xuất theo as_of."

Nguồn: Doc_for_v2 file 2 (12 vấn đề, mục ưu tiên v2), file 3 (D1–D4, D7), file 4 v1.1 (mục 10: quy trình), file 5 (S14);
chuẩn dữ liệu và schema: spec 001.

## Quy trình từ file tải tay tới manifest (chủ dự án chốt 2026-12-21)

Văn bản được **tải tay** (các cổng chính thống chặn tải tự động). Người tải chỉ làm việc với `Data/danh_muc/catalog.csv` và
`Data/nhap/{nhom}/` (`nhom` theo danh mục: `quy_pham`, `an_le`, `giai_dap`, `ban_an`), tên file bắt đầu bằng `id` = mã dòng trong danh mục. Dữ liệu nằm ngoài repo, trong `Data/` cạnh repo (`danh_muc/`, `nhap/`, `xu_ly/`, `van_ban/`; `be/data_paths.py`; spec 001, Assumptions). Mọi bước sau đó tự động, trừ bước duyệt:

| Bước | Ai | Việc | Ra |
|---|---|---|---|
| B1 Nhận file | Code | Khớp `nhap/{nhom}/{id}.*` với dòng danh mục; `file_sha256`, loại bản trùng; `.doc` → `.docx` (giữ gốc); PDF: kiểm lớp chữ; sinh `doc_id` từ `official_number`; đặt tên | bản chép đã đặt tên và `intake.json` trong `xu_ly/{id}/` |
| B2 Tách cấu trúc | Code | Phần/Chương/Mục/Điều/Khoản/Điểm; bảng Markdown; tách chú thích VBHN; trích sẵn các trường có quy luật (số hiệu, dòng "…, ngày … tháng … năm …", cơ quan ban hành) | `xu_ly/{id}/text.md` (toàn văn bản chữ, nơi agent chép câu trích), `structure.json`, giá trị `method = file_text` |
| B3 Đề xuất | Agent (Gemini trong Antigravity; Claude làm được cùng định dạng) | Đọc phần đầu văn bản, trang nguồn đã lưu (nếu có), chú thích, điều khoản thi hành; đề xuất các trường còn thiếu và quan hệ, **mỗi giá trị kèm câu trích nguyên văn** | `xu_ly/{id}/proposed.meta.json`, `proposed.relations.jsonl` (`method = agent`) |
| B4 Kiểm | Code | JSON Schema (spec 001); câu trích có trong file nguồn và khớp giá trị; kết luận tình trạng hiệu lực từ văn bản và gắn cờ khi khác danh mục (FR-026, FR-027); checklist file 4 mục 10; so văn bản ↔ danh mục, và trang nguồn đã lưu nếu có | `xu_ly/{id}/report.md` + `report.json`, hàng đợi duyệt |
| B5 Duyệt | Người (khác người tải) | Xem báo cáo, sửa/chấp nhận mục bị gắn cờ, mở `source_url` xác nhận tình trạng hiệu lực, điền `verified_by` | `.meta.json`, `manifest.jsonl`, `relations.jsonl`; danh mục `da_duyet` |

Sau B5, ingestion (các User Story dưới đây) đọc `manifest.jsonl`, `relations.jsonl` và tách chunk.

**Sửa đổi 2026-12-22 (chủ dự án chốt; căn cứ `notes/parser-v1-review.md`, `notes/parser-v2-plan.md`):**
- Chunk: giữ đơn vị Điều rồi Khoản; Điều quá dài chia **theo cấu trúc**, mỗi Khoản một chunk, không cắt theo ký tự/token như v1 (FR-006). Bản chốt 2026-12-22 chia theo ngữ nghĩa; đổi ngày 2026-12-25 sau khi đo (research R20).
- Án lệ là loại tài liệu riêng (spec 001 FR-022 đến FR-025): cây cấu trúc riêng, chia chunk theo vai trò từng phần, index riêng, truy xuất trả cả gói (User Story 5, FR-019 đến FR-022).
- `.doc`: giữ research R4 (LibreOffice; không có thì dừng), không dùng Word COM.
- Tên đương sự trong án lệ giữ như bản công bố (spec 001 FR-025).
- Lỗi của parser v1 là test mặc định của v2: `be/tests/regressions/parser_v1_cases.json`.

## Clarifications

### Session 2026-12-25 (issue #98)

- Q: Router lĩnh vực lọc cứng hay lọc mềm? → A: Lọc mềm: cộng điểm cho lĩnh vực dự đoán, không loại lĩnh vực khác, luôn tìm cả nhóm văn bản dùng chung (FR-011).
- Q: Có bật tìm kiếm lai dense + sparse không? → A: Chưa. Đo trên kho mới ở T036, so dense với dense + sparse, trên cả câu đủ ý và câu ngắn; không đo kho cũ. ColBERT xem lại sau khi có số đo.

## User Scenarios & Testing *(mandatory)*

### User Story 0 - Xử lý một lô văn bản tải tay tới hàng đợi duyệt (Priority: P1)

Người tải thả docx vào `nhap/{nhom}/` với tên `{id}.*`, đổi `download_status = da_tai`. Chạy quy trình: B1, B2, B4
chạy bằng code; B3 do agent làm theo lời giao việc; người duyệt chỉ xem các mục bị gắn cờ.

**Why this priority**: Đây là cửa vào của mọi dữ liệu; làm tay từng trường là nguồn của lỗi dữ liệu lao động hiện tại (#3).

**Independent Test**: Lô thử 5 văn bản (1 VBHN có chú thích, 1 nghị định có phụ lục, 1 chỉ có PDF có lớp chữ, 1 file `.doc`,
1 bản trùng); chạy B1–B4; báo cáo nêu đúng: bản trùng bị loại, `.doc` được chuyển, PDF không qua OCR, chú thích tách khỏi
nội dung, mọi giá trị agent có câu trích được kiểm.

**Acceptance Scenarios**:

1. **Given** `nhap/quy_pham/` có `LD-02.docx`, **When** chạy B1, **Then** bản chép được đặt tên `145_2020_ND-CP__…docx` trong `xu_ly/LD-02/` (B5 chép vào `van_ban/lao_dong/nghi_dinh/`), `doc_id = 145_2020_ND-CP`, file gốc trong inbox không bị sửa.
2. **Given** văn bản trong `nhap/` không có `{id}.html`, **When** chạy B1–B4, **Then** văn bản không bị dừng; báo cáo có mục `status_unconfirmed` kèm `source_url` để người duyệt mở kiểm.
3. **Given** agent đề xuất `valid_from` với câu trích không có trong file được nêu, **When** chạy B4, **Then** giá trị bị loại và văn bản vào hàng đợi duyệt.
4. **Given** số hiệu trong văn bản khác `official_number` trong danh mục, **When** chạy B4, **Then** báo cáo gắn cờ "lệch danh mục".
5. **Given** chạy lại B1–B4 trên cùng inbox, **Then** kết quả giống hệt, không nhân đôi file hay dòng.
6. **Given** danh mục ghi NĐ A `con_hieu_luc`, và NĐ B có câu "Nghị định A hết hiệu lực kể từ ngày Nghị định này có hiệu lực", **When** bộ đọc xử lý B, **Then** `status` của A thành `het_hieu_luc_toan_bo`, báo cáo có cờ `status_conflict` nêu giá trị cũ, giá trị mới và câu trích.
7. **Given** danh mục ghi `chua_xac_dinh` và không văn bản nào trong kho nói về hiệu lực của văn bản đó, **When** chạy B4, **Then** `status` giữ `chua_xac_dinh`, văn bản không bị chặn vì `status`.
8. **Given** dòng danh mục `download_status = bo_qua` và trong `nhap/` có file của dòng đó, **When** chạy B1–B5 với `--all`, **Then** không có `xu_ly/{id}/`, không có chunk, báo cáo nêu file thừa.

---


### User Story 1 - Không trích dẫn quy định hết hiệu lực (Priority: P1)

Người dùng hỏi một câu về lao động kèm thời điểm (hoặc mặc định hôm nay). Hệ thống truy xuất các đoạn có hiệu lực tại thời
điểm đó, kèm các đoạn sắp có hiệu lực, và gắn nhãn cho từng đoạn. Nhãn dùng để trả lời rõ quy định nào đang áp dụng, quy định nào
sắp áp dụng từ ngày nào; không dùng để giấu quy định sắp tới. Văn bản đã bị thay vẫn có trong kho nhưng không được dùng như
đang có hiệu lực.

**Why this priority**: Vấn đề "Chặn" số 1–2 của file 2; sai thời điểm không nhận ra được bằng mắt.

**Independent Test**: Bộ câu hỏi rơi vào văn bản đã bị thay (BLLĐ 2012, NĐ 12/2022); với `as_of` hôm nay không có đoạn
nào của văn bản cũ trong top-k; với `as_of` trước ngày thay thì có.

**Acceptance Scenarios**:

1. **Given** NĐ 12/2022 có `valid_to = 2026-09-09`, **When** truy xuất với `as_of = 2026-12-20`, **Then** không trả đoạn nào của NĐ 12/2022.
2. **Given** cùng câu hỏi với `as_of = 2025-06-01`, **When** truy xuất, **Then** đoạn của NĐ 12/2022 được phép xuất hiện.
3. **Given** một Điều đang áp dụng và bản sửa đổi của nó có `valid_from = 2027-03-01`, **When** truy xuất ngày 2027-01-01 với `as_of` là hôm đó, **Then** trả cả hai: bản đang áp dụng nhãn `dang_hieu_luc`, bản sửa đổi nhãn `sap_hieu_luc` kèm ngày 2027-03-01.
4. **Given** quy định có `valid_from` muộn hơn ngày hỏi quá 12 tháng, **When** truy xuất với `as_of` là ngày hỏi, **Then** không trả đoạn đó.
5. **Given** ba văn bản cùng khớp câu hỏi, `status` lần lượt là `con_hieu_luc`, `het_hieu_luc_mot_phan`, `chua_xac_dinh`, đều có `valid_from` trước `as_of`, **When** truy xuất, **Then** cả ba được xét như nhau, không văn bản nào bị loại hay hạ điểm vì `status`.
6. **Given** ngày hỏi là 2027-01-15 và quy định có `valid_from = 2026-01-01`, **When** truy xuất với `as_of = 2025-06-01`, **Then** không trả đoạn đó, nhóm `sap_hieu_luc` rỗng.
7. **Given** một Điều ngắn của VBHN có hai Khoản, quan hệ đã duyệt chỉ sửa Khoản 2 từ 2027-03-01, **When** chia chunk rồi truy xuất ngày 2027-01-01, **Then** hai Khoản là hai chunk; Khoản 1 nhãn `dang_hieu_luc`, Khoản 2 nhãn `sap_hieu_luc` kèm ngày.
8. **Given** VBHN có Khoản 2 đã sửa, áp dụng từ 2027-03-01, và kho không có văn bản nào chứa chữ đang áp dụng của Khoản đó, **When** ingest rồi truy xuất ngày 2027-01-01, **Then** IngestReport có `current_text_missing`; chunk Khoản 2 được trả với nhãn `sap_hieu_luc` và cờ `thieu_ban_hien_hanh`.

---

### User Story 2 - Trích dẫn đọc được và mở được nguồn (Priority: P1)

Mọi đoạn được hiển thị có tên văn bản chính thức, số hiệu, Điều (kèm tên Điều)/Khoản/Điểm và đường dẫn nguồn chính thống.

**Why this priority**: Vấn đề 5–6 của file 2; luật sư cần đối chiếu bản gốc.

**Independent Test**: Lấy ngẫu nhiên 50 chunk sau ingest; 100% có `short_name`, `official_number`, `article_title` (trừ phần mở đầu/phụ lục) và `source_url`.

**Acceptance Scenarios**:

1. **Given** chunk Khoản 2 Điều 36 BLLĐ, **When** đưa cho LLM, **Then** nội dung có dòng "Điều 36. <tên điều>" trước nội dung khoản.

---

### User Story 3 - Chunk sạch, không trùng, đúng cấu trúc (Priority: P2)

Index không còn chunk chỉ là tiêu đề, không có bản trùng nguyên văn; Khoản/Điểm có liên kết tới Điều cha; bảng (mức
lương, mức phạt) giữ được cấu trúc hàng/cột; văn bản có số Điều không đơn điệu bị chặn và báo lại (S14).

**Why this priority**: Vấn đề 4, 7, 9, 10, 11 của file 2; ảnh hưởng chất lượng truy xuất cho rà soát hợp đồng.

**Independent Test**: Chạy bộ đo dữ liệu sau ingest và so với số đo file 2.

**Acceptance Scenarios**:

1. **Given** Điều có tiêu đề và 3 khoản, **When** ingest, **Then** không có chunk nào chỉ chứa dòng tiêu đề; mỗi chunk khoản có `parent_chunk_id` là mã của Điều chứa nó, và lấy lại được đủ các chunk của Điều đó.
2. **Given** một văn bản có số Điều nhảy ngược mà người duyệt chưa giải thích, **When** ingest, **Then** văn bản bị chặn và có báo cáo.
3. **Given** file Word có ảnh nằm trong Khoản 2 Điều 5, **When** ingest, **Then** văn bản bị chặn, báo cáo nêu `d5k2`; người duyệt ghi lý do cho qua trong `review.json` thì văn bản ra chunk (FR-033).
4. **Given** văn bản mẹ bị chặn và file phụ lục của nó đọc được, **When** ingest, **Then** phụ lục cũng bị chặn, lý do nêu văn bản mẹ (FR-034).

---

### User Story 4 - Gắn thẻ điều luật quy định nội dung bắt buộc của hợp đồng (Priority: P2)

Các điều quy định nội dung, hình thức hoặc điều kiện của hợp đồng mang thẻ `contract_types`; truy xuất được checklist theo loại hợp đồng
(D7), phục vụ spec 007 và 011. Mỗi mục ghi mức độ, vì luật viết khác nhau: có điều ghi "phải" (Điều 21 BLLĐ 2019), có điều chỉ ghi "có thể
có" (Điều 398 BLDS 2015).

**Independent Test**: Truy vấn theo `contract_types = hd_lao_dong` trả đúng các điều đã gắn thẻ.

**Acceptance Scenarios**:

1. **Given** loại `hd_lao_dong`, **When** lấy checklist, **Then** có Điều 21 BLLĐ 2019 kèm các khoản nội dung, mức `bat_buoc`.
2. **Given** một mục dẫn Điều 398 BLDS 2015, **When** lấy checklist, **Then** mục đó có mức `nen_co`, không bao giờ là `bat_buoc`.

---

### User Story 5 - Nhập án lệ và truy xuất theo gói (Priority: P2)

Người tải thả án lệ (docx và trang án lệ đã lưu) vào `nhap/an_le/` (`AL-….*`). Quy trình B1–B5 nhận biết án lệ, tách các mục (Nguồn, Vị
trí, Khái quát, Quy định liên quan, Từ khóa, Nội dung vụ án, Nhận định, Quyết định, Nội dung án lệ), sinh meta `precedent`
và chunk theo vai trò. Khi truy xuất, một chunk án lệ khớp kéo theo cả gói: thẻ án lệ, Nội dung án lệ, Nhận định, Quyết định.

**Why this priority**: Án lệ cho biết Tòa đã xử một tình huống cụ thể ra sao; là căn cứ cho sinh giả thuyết và cho giả thuyết
cảnh báo khi rà soát, soạn hợp đồng. Nhưng án lệ không phải văn bản quy phạm, nên phải tách khỏi kho luật và luôn hiện kèm
lập luận, kết quả của vụ gốc: một vụ mới giống bề ngoài vẫn có thể xử khác nếu yếu tố quyết định khác.

**Independent Test**: Án lệ 04/2016/AL (đã có, `nhap/an_le/AL-04-2016.docx`) và một án lệ tổng hợp tên giả có đánh số đoạn [n] trong test:
đủ 9 mục, đoạn nhận định được trích trong Nội dung án lệ được đánh dấu, chunk đạt `chunk.schema.json`, truy xuất trả đủ gói.

**Acceptance Scenarios**:

1. **Given** án lệ 04/2016/AL, **When** chạy B2, **Then** `structure.json` có đủ các mục; câu "Hội đồng Thẩm phán … nhận định:" mở phần Nhận định dù không phải dòng tiêu đề; câu "Bởi các lẽ trên, căn cứ …" thuộc Quyết định.
2. **Given** án lệ thiếu mục Khái quát hoặc Nội dung án lệ, **When** chạy B2, **Then** văn bản dừng với lý do, không đoán.
3. **Given** đoạn trong Nội dung án lệ trùng một đoạn nhận định, **When** chia chunk, **Then** chunk chứa đoạn đó có `is_precedent_holding = true` và không bị gộp với đoạn nhận định khác.
4. **Given** câu hỏi khớp một chunk Nhận định, **When** truy xuất án lệ, **Then** kết quả có thẻ án lệ, Nội dung án lệ, Nhận định và Quyết định của cùng án lệ, ghi rõ đó là án lệ (không phải văn bản quy phạm).

### Edge Cases

- Điều bị sửa ở thời điểm khác văn bản: `valid_from/valid_to` cấp chunk ghi đè cấp văn bản.
- VBHN và văn bản gốc cùng có trong kho: VBHN ưu tiên khi truy xuất (file 5, S5); không nhân đôi top-k, kể cả khi hai bên chia chunk khác nhau (`d36k3` và `d36k2-k4`). Người tải có thể tải cả hai, không bị coi là trùng.
- Dòng "Tải một phần" mà người tải nộp toàn văn, hoặc tải lại văn bản đã có: nhận bình thường, xử lý theo data-model §12.
- Văn bản `chua_co_hieu_luc`: được truy xuất với nhãn `sap_hieu_luc` nếu có hiệu lực trong 12 tháng kể từ ngày hỏi (FR-004); không bao giờ trả như đang áp dụng tại `as_of`.
- Văn bản `het_hieu_luc_mot_phan`: cả văn bản được dùng như còn hiệu lực, riêng Điều/Khoản đã bị bãi bỏ hoặc thay theo quan hệ đã duyệt có `valid_to` nên không được trả sau ngày đó.
- Văn bản gốc được bổ sung, hoặc bị sửa ở một điểm, mà kho chưa có VBHN gộp phần đó: chunk cũ vẫn được dùng vì phần còn lại còn áp dụng, trả kèm quy định sửa đổi (FR-004, research R12).
- Dòng `bo_qua` có file trong `nhap/`: không xử lý, không xóa file, nêu tên file trong báo cáo (FR-028).
- Các căn cứ của bộ đọc trái nhau: không kết luận, giữ giá trị danh mục, gắn cờ để người duyệt quyết.
- Không thấy căn cứ nào về hiệu lực: không được suy ra "còn hiệu lực"; giữ giá trị danh mục.
- Có quy định sắp hiệu lực mà kho không có bản đang áp dụng của cùng vị trí: vẫn trả, kèm cờ `thieu_ban_hien_hanh` (FR-035).
- Collection cũ `legal_chunks` phải giữ nguyên để so sánh (không ghi đè).
- Re-ingest nhiều lần cho cùng kết quả (id xác định).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Ingestion MUST đọc văn bản từ `manifest.jsonl` (spec 001) thay vì suy metadata từ tên thư mục/tên file; bỏ `status = in_force` gán cứng.
- **FR-002**: Mỗi chunk MUST đạt `contracts/chunk.schema.json` của spec 001 (chunk_id dạng `{doc_id}#d{dieu}k{khoan}p{diem}[~{n}]`, article_title, parent_chunk_id, valid_from, valid_to, has_table, groups, domain, contract_types, content_hash, char_start/char_end, cross_refs).
- **FR-003**: Payload Qdrant MUST chứa các trường cần lọc và trích dẫn: hiệu lực, định danh, nguồn, article_title, groups, contract_types.
- **FR-004**: Truy xuất MUST nhận tham số `as_of` và trả hai nhóm, mỗi chunk kèm `hieu_luc` và `valid_from`: `dang_hieu_luc` (`valid_from ≤ as_of`, `valid_to` rỗng hoặc `≥ as_of`) và `sap_hieu_luc` (`as_of < valid_from ≤` ngày hỏi + 12 tháng; ngày hỏi là ngày chạy truy vấn). Nhóm `sap_hieu_luc` chỉ có khi `as_of` là ngày hỏi hoặc sau đó; hỏi về quá khứ thì nhóm này rỗng (chủ dự án chốt 2026-12-25, #93). Nhóm `sap_hieu_luc` có số lượng riêng, không chiếm chỗ của nhóm `dang_hieu_luc`. Chunk của văn bản gốc còn dùng dù đã bị sửa một phần (research R12) MUST được trả kèm chunk của quy định sửa đổi, khi quy định đó thuộc một trong hai nhóm. Chunk đã hết hiệu lực tại `as_of` không được trả. `status` MUST NOT là điều kiện lọc hay trừ điểm: `con_hieu_luc`, `het_hieu_luc_mot_phan`, `chua_xac_dinh` ngang nhau (spec 001 FR-029).
- **FR-005**: Nội dung đưa cho LLM MUST có tiêu đề Điều (và tên Chương/Mục nếu có); chunk chỉ có tiêu đề MUST được gộp. Tiêu đề được ghép lúc dựng chữ cho embedding và LLM, không chèn vào `content`: `content` MUST là nguyên văn của `text.md` tại `char_start`–`char_end` (chủ dự án chốt 2026-12-25), chỉ khác ở chỗ bỏ dấu chú thích và lặp hàng tiêu đề của bảng bị chia (FR-006).
- **FR-006**: Đơn vị chunk mặc định là Điều. Điều dài hơn `CHUNK_MAX_CHARS` (mặc định 2000) MUST được chia theo cấu trúc, bằng quy tắc, không gọi model: mỗi Khoản một chunk; Khoản ngắn hơn `CHUNK_MIN_CHARS` (mặc định 250) gộp với Khoản kề khi tổng không quá `CHUNK_MAX_CHARS`, không gộp được thì giữ chunk nhỏ kèm cảnh báo; Khoản không dài hơn `CHUNK_MAX_CHARS` không bao giờ bị cắt. Khoản dài hơn: tách riêng từng ví dụ, rồi cắt ở đầu điểm, đoạn, câu. Ví dụ, công thức kèm phần "Trong đó", bảng kèm tên bảng là **khối liền**: không cắt khi không dài hơn `CHUNK_SOLID_MAX_CHARS` (mặc định 3000) (chủ dự án chốt 2026-12-25). Bảng dài hơn mức đó chỉ được cắt **giữa hai hàng**, hàng tiêu đề lặp lại ở mọi mảnh (chủ dự án chốt 2026-12-25). Phụ lục dài hơn `CHUNK_MAX_CHARS` chia theo đề mục (I., II., "Mẫu số N"), rồi mục đánh số, rồi đoạn và hàng bảng, không chia theo Điều/Khoản. Trong văn bản sửa đổi, Khoản dài hơn `CHUNK_MAX_CHARS` được cắt thêm ở đầu Điều, Khoản, điểm nằm trong phần trích “…”; các đơn vị được trích không có locator riêng. Tên Điều hoặc câu dẫn ngắn không đứng riêng thành chunk: khi nó cộng với Khoản vừa ngưỡng mà vượt ngưỡng thì giữ chung và ghi cảnh báo (chủ dự án chốt 2026-12-25). Mọi chunk mang tiêu đề Điều (FR-005), locator dạng khoảng khi gồm nhiều Khoản (`d36k2-k4`), ghi `chunk_method`; các mảnh của cùng một đơn vị có `chunk_id` khác nhau nhờ hậu tố `~{n}` (spec 001 FR-020). Cùng đầu vào, cùng `parser_version` và cùng các ngưỡng MUST cho cùng ranh giới. Giữ bảng ở dạng có cấu trúc; bảng lấy từ PDF là chữ thô nên MUST có cảnh báo để người duyệt xem (research R5). Căn cứ chọn cách chia và số đo: research R20. Phần Nhận định của án lệ vẫn chia theo ngữ nghĩa (FR-020, research R17).
- **FR-007**: Ingestion MUST khử trùng theo `content_hash` và `file_sha256`; VBHN và văn bản gốc không cùng chiếm top-k cho cùng một quy định; văn bản sửa đổi và VBHN đã gộp nó cũng vậy. Cùng một quy định được xét theo **vị trí giao nhau**, không đòi `locator` trùng hệt (research R14, chủ dự án duyệt 2026-12-26). Trùng được xử lý theo trạng thái, không xóa file nào (data-model §12): cùng văn bản nhiều file thì chọn theo dạng file; văn bản gốc và VBHN thì giữ cả hai và chọn theo hiệu lực tại thời điểm hỏi.
- **FR-008**: Ingestion MUST kiểm tra cấu trúc (số Điều/Khoản/Điểm tăng liên tục) và chặn văn bản vi phạm không có giải thích. B2 MUST ghi mọi lỗi chặn vào `errors` của `structure.json` rồi chạy tiếp; B4 đưa từng lỗi vào hàng đợi duyệt, mã `structure_error`, mức `block`. Giải thích MUST do người ghi trong `review.json` (`accept` kèm `note`). Cột `notes` của danh mục MUST NOT được coi là lời giải thích, vì cột này dùng cho nhiều việc khác. Agent và code MUST NOT tự ghi giải thích để văn bản qua kiểm tra (chủ dự án chốt 2026-12-25). B5 MUST ghi từng lỗi đã được giải thích kèm nguyên văn lời giải thích vào `accepted_issues` của meta (spec 001 `document-meta.schema.json`); bước chia chunk MUST chỉ bỏ qua lỗi trùng `code` và `detail` với một mục ở đó, lỗi khác vẫn chặn, và MUST NOT đọc `notes` của meta thay cho trường này (chủ dự án chốt 2026-12-25).
- **FR-009**: Ingestion MUST ghi vào collection mới (ví dụ `legal_chunks_v2`) với checksum, không thay đổi collection cũ.
- **FR-010**: Hệ thống MUST lưu danh sách điều luật gắn `contract_types` dạng dữ liệu được duyệt, truy xuất được theo loại hợp đồng. Mỗi dòng ghi `doc_id` của văn bản gốc; thẻ MUST được gắn cho chunk của văn bản đó và của mọi VBHN hợp nhất nó (`consolidates`), và MUST NOT mất khi khử trùng (FR-007). Checklist lấy ra theo `as_of` không lặp một quy định hai lần (chủ dự án duyệt 2026-12-26). Mỗi dòng MUST ghi `loai` (`noi_dung`, `hinh_thuc`, `dieu_kien`), `muc_do` (`bat_buoc`, `nen_co`, `cam`), câu trích nguyên văn cho thấy mức độ đó và người duyệt; `bat_buoc` chỉ dùng khi luật ghi là phải có. Dòng thiếu người duyệt MUST NOT được dùng.
- **FR-011**: Lĩnh vực do router dự đoán MUST NOT là điều kiện loại chunk; nó chỉ cộng điểm cho chunk của lĩnh vực đó. Nhóm văn bản dùng chung (`domain = chung`) MUST luôn được tìm, dù router dự đoán lĩnh vực nào (chủ dự án chốt 2026-12-25, #98). Router không chắc thì không cộng điểm. Lĩnh vực do người gọi chỉ định vẫn là bộ lọc, như hiện nay. Mức cộng đo khi kho có dữ liệu hôn nhân gia đình và đất đai; tính năng sau công tắc mặc định tắt (research R22, T061).
- **FR-012**: B1 MUST nhận file từ `Data/nhap/{nhom}/`, `nhom` là `quy_pham` (`catalog.csv`), `an_le`, `giai_dap` hoặc `ban_an`; không có thư mục riêng cho từng văn bản (chủ dự án chốt 2026-12-23). Riêng `quy_pham` chia theo mảng, là hai chữ đầu của mã: `LD/`, `HN/`, `DD/`, `CH/`; B1 tìm cả trong thư mục con. File khớp với dòng danh mục qua mã ở đầu tên: `{id}.pdf`, `{id}_2.html`, `{id}_pl01.docx`; file không khớp mã nào thì báo, không đoán. Không sửa file trong inbox. Thiếu docx (hoặc PDF khi không có bản chữ), hoặc dòng danh mục thiếu `source_url` thì dừng ở B1. Bản lưu trang nguồn không bắt buộc (spec 001 FR-013): thiếu thì chạy tiếp.
- **FR-013**: B1 MUST chuyển `.doc` sang `.docx` (giữ file gốc), xử lý PDF theo kết quả FR-025 (`chu`: trích bằng code, `text_source = pdf_text`; `scan`, `scan_co_chu`, `loi_font`, `lan_lon`: `text_source = ocr`, chuyển spec 009; chưa có kết quả, hoặc code và model khác nhau mà người duyệt chưa quyết: dừng), sinh `doc_id` từ `official_number` theo quy tắc spec 001 và đặt tên, đặt thư mục theo spec 001.
- **FR-014**: B2 MUST tách cấu trúc bằng code, không gọi LLM; trích sẵn bằng code các trường có quy luật (số hiệu, ngày ban hành, cơ quan ban hành, người ký) với `method = file_text` và câu trích.
- **FR-015**: B3 MUST chạy được bởi agent trong IDE (Gemini trong Antigravity) mà không cần khóa API: lời giao việc chuẩn là skill `.Agent/skills/intake-b3/SKILL.md` (gọi `intake-b3 <id>`); agent chỉ ghi vào `xu_ly/{id}/proposed.*`, không ghi `manifest.jsonl`, `relations.jsonl` hay file trong thư mục lĩnh vực.
- **FR-016**: B4 MUST kiểm theo spec 001 (schema, câu trích, quan hệ) và đối chiếu nội dung văn bản với dòng danh mục, và với trang nguồn đã lưu nếu có. `status` lấy từ kết luận của bộ đọc khi có (FR-026), không có thì từ cột `status` của danh mục. Giá trị danh mục mà máy không đối chiếu được thì B4 đưa vào hàng đợi mã `status_unconfirmed` (chặn duyệt) kèm `source_url`, tới khi người duyệt mở link xác nhận; riêng `chua_xac_dinh` không sinh mã này; mọi chỗ lệch vào hàng đợi duyệt kèm lý do. B4 tính `relation_id` cho quan hệ B3 đề xuất; câu trích của quan hệ phải chứa số hiệu văn bản kia, và `effective_from` bằng ngày trong câu trích, hoặc bằng `valid_from` đã kiểm của văn bản source khi câu không có ngày. VBHN có chú thích sửa đổi, bổ sung, thay thế hoặc bãi bỏ mà chưa có quan hệ tương ứng MUST bị chặn duyệt (mã `amendment_without_relation`), vì đoạn đã sửa sẽ mang ngày của văn bản gốc (chủ dự án chốt 2026-12-25, #93).
- **FR-017**: B5 MUST là bước duy nhất ghi `.meta.json`, `manifest.jsonl`, `relations.jsonl`, đổi `download_status = da_duyet` và cập nhật `status` trong danh mục theo FR-027; người duyệt khác người tải.
- **FR-018**: B1, B2, B4 MUST chạy offline (không mạng, không model, không khóa API), xác định (cùng đầu vào → cùng kết quả) và chạy lại an toàn.
- **FR-019**: B1 MUST nhận án lệ từ `Data/nhap/an_le/` khớp dòng `an_le.csv` (spec 001 FR-022); B2 MUST nhận biết án lệ (dòng danh mục và dòng đầu "Án lệ số NN/YYYY/AL" phải khớp, lệch thì dừng) và tách theo cây án lệ (data-model §10), không theo Điều/Khoản.
- **FR-020**: Chunk án lệ MUST chia theo vai trò: phần giới thiệu thành một chunk thẻ án lệ (theo cấu trúc; chia đệ quy chỉ khi vượt ngưỡng); Nội dung vụ án theo mốc trình bày (nguyên đơn, bị đơn, người liên quan, sơ thẩm, phúc thẩm, kháng nghị) rồi chia đệ quy theo đoạn, câu; Nhận định chia theo ngữ nghĩa trên đơn vị đoạn, đoạn được trích trong Nội dung án lệ luôn là ranh giới; Quyết định một chunk (chỉ tách theo mục khi vượt ngưỡng); Nội dung án lệ một chunk, không bao giờ chia, giữ nguyên văn. Mỗi chunk ghi `part_role`.
- **FR-021**: Chunk án lệ MUST ghi vào collection riêng (ví dụ `precedent_chunks_v2`), không trộn với văn bản quy phạm; truy xuất án lệ MUST trả cả gói của án lệ khớp (thẻ, Nội dung án lệ, Nhận định, Quyết định; Nội dung vụ án khi cần so tình tiết) và câu trả lời MUST ghi rõ đó là án lệ, phần nào là Nội dung án lệ.
- **FR-022**: `precedent.quy_dinh_lien_quan` MUST được nối sang `doc_id` và locator khi văn bản có trong kho (văn bản đã hết hiệu lực vẫn nối, kèm `status`), để truy xuất được từ Điều luật sang án lệ.
- **FR-023**: Giải đáp vướng mắc (spec 001 FR-026) MUST được tách theo phần và câu hỏi–đáp (data-model §11), mỗi cặp hỏi–đáp một chunk, chỉ index các phần thuộc phạm vi dân sự; giải đáp dạng PDF scan đi qua OCR (spec 009) rồi dừng chờ người duyệt đối chiếu toàn văn từng từ, xong mới sang B2 (spec 001 FR-026); viện dẫn trong câu trả lời được nối sang văn bản trong kho và B4 gắn cờ khi điều luật được viện dẫn đã hết hiệu lực.
- **FR-024**: Bản án công bố (spec 001 FR-027) MUST dùng lớp bản án của bộ tách án lệ (data-model §10), không viết bộ tách riêng; chunk như phần tương ứng của án lệ, xếp sau án lệ khi truy xuất.
- **FR-025**: Sau khi người tải nộp file và trước B2, mỗi file trong `Data/nhap/` MUST được kiểm dạng file: code đo trước (đuôi thật, số trang, số ký tự mỗi trang, tỷ lệ ký tự tiếng Việt), rồi một model nhẹ xem mẫu (trang đầu, giữa, cuối và đoạn chữ trích được), không đọc toàn văn. Kết quả là một trong: `chu` (trích chữ được), `scan` (cần OCR), `scan_co_chu` (ảnh scan kèm lớp chữ do máy khác OCR, không dùng lớp chữ đó, vẫn OCR và đối chiếu), `lan_lon` (trang có chữ, trang là ảnh; ghi số trang cần OCR), `loi_font` (có lớp chữ nhưng vỡ), `doc_cu` (file .doc, chuyển docx rồi kiểm lại), `hong` (rỗng, không mở được, sai văn bản), kèm lý do một câu. Model chỉ phân loại, không chép hay sửa nội dung; code và model khác kết quả thì gắn cờ cho người duyệt.
- **FR-026**: Bộ đọc văn bản MUST tự xác định tình trạng hiệu lực của từng văn bản, không dựa vào danh mục (chủ dự án chốt 2026-12-24). B2/B3 trích điều khoản thi hành và chú thích VBHN kèm câu trích; B4 kết luận bằng code theo research R19 từ các căn cứ đã kiểm: ngày có hiệu lực trong chính văn bản, quan hệ `repeals`/`replaces`/`amends` của văn bản khác trong kho, trang nguồn đã lưu. Kết quả là một `status` kèm câu trích, hoặc "không kết luận". Văn bản không tự nói nó đã bị thay về sau, nên không tìm thấy căn cứ MUST NOT được coi là còn hiệu lực. Mỗi lần nhập văn bản mới, B4 MUST kết luận lại cho các văn bản mà nó bãi bỏ, thay thế hoặc sửa đổi.
- **FR-027**: Kết luận của bộ đọc khác `status` trong danh mục thì MUST lấy kết luận của bộ đọc và gắn cờ `status_conflict` trong báo cáo B4. B5 ghi giá trị mới vào meta, manifest và cột `status` của danh mục, đồng thời thêm một dòng vào `xu_ly/bao_cao_hieu_luc.csv`: mã dòng, số hiệu, giá trị cũ, giá trị mới, câu trích, văn bản chứa câu trích, ngày. Không được thay mà không báo. Người duyệt đổi lại được trong `review.json`. "Không kết luận" MUST NOT thay giá trị nào.
- **FR-028**: Dòng danh mục có `download_status = bo_qua` MUST được bỏ qua ở mọi bước: không nhận file, không trích, không chia chunk, không vào manifest hay index, kể cả khi trong `nhap/` có file của dòng đó (chủ dự án chốt 2026-12-24). Báo cáo chỉ đếm số dòng bỏ qua và nêu file thừa nếu có; không coi là lỗi.
- **FR-029**: Mọi ký tự khác khoảng trắng của `text.md` MUST thuộc một nút của cây cấu trúc hoặc một vùng trong `excluded_ranges` có lý do (`noi_nhan`, `chu_ky`, `tieu_de`: dòng tiêu đề Phần, Chương, Mục; chủ dự án duyệt thêm 2026-12-25); không ký tự nào bị bỏ mà không ghi (chủ dự án chốt 2026-12-25). Vùng loại không được chia chunk nhưng vẫn còn trong `text.md`. Điều khoản thi hành là Điều bình thường, MUST NOT bị loại.
- **FR-030**: B2 MUST gắn `provision_roles` cho Điều thuộc phần thi hành: `hieu_luc` (hiệu lực, bãi bỏ, thay thế), `chuyen_tiep` (quy định chuyển tiếp), `trach_nhiem` (trách nhiệm thi hành, hướng dẫn), bằng code theo data-model §3; một Điều có thể mang nhiều nhãn. Nhãn được chép sang chunk và payload. Không nhận được thì để trống, không đoán (chủ dự án chốt 2026-12-25).
- **FR-031**: Khi văn bản ghi một số Điều, Khoản hoặc điểm có hiệu lực khác ngày với cả văn bản, ngày đó MUST được ghi vào `effective_exceptions` của meta (spec 001 FR-031) kèm câu trích, và ghi đè `valid_from` của đúng các chunk đó (research R12). Các đơn vị khác `valid_from` vì lý do này MUST NOT nằm chung một chunk (chủ dự án chốt 2026-12-25). Khoản bị một quan hệ đã duyệt sửa, bổ sung, thay thế hoặc bãi bỏ cũng MUST là chunk riêng; chỉ một điểm bị sửa thì cả Khoản đó trong VBHN nhận ngày của phần sửa (chủ dự án chốt 2026-12-25, research R12).
- **FR-032**: Chunk văn bản quy phạm MUST ghi `cross_refs`: mỗi viện dẫn tới một Điều, Khoản, điểm hoặc văn bản khác là một mục gồm câu chữ gốc, vị trí trong `text.md` và đích (`doc_id`, `locator`), trích bằng code theo research R21 (chủ dự án chốt 2026-12-25). Không xác định chắc được đích thì đích là `null`, MUST NOT đoán. Đợt này chỉ trích và lưu; truy xuất đi theo liên kết chưa làm.
- **FR-033**: Ảnh, biểu đồ, sơ đồ trong file Word MUST được ghi theo vị trí, không bỏ qua im lặng (chủ dự án chốt 2026-12-25). Nằm trong một Điều hoặc phụ lục thì là lỗi chặn `image_not_read`, nêu locator của đơn vị nhỏ nhất chứa ảnh, xử lý như FR-008; ảnh trong chú thích tính theo chỗ đặt dấu chú thích. Nằm ở phần mở đầu, dòng tiêu đề, nơi nhận hoặc khối chữ ký thì chỉ cảnh báo. Người duyệt chỉ cho qua ảnh không chứa nội dung của văn bản; ảnh có công thức, bảng hoặc chữ thì phải dùng file khác có chữ, hoặc OCR (spec 009).
- **FR-034**: File phụ lục riêng (`doc_type = phu_luc`) (chủ dự án chốt 2026-12-25): phần chữ đứng trước tên phụ lục không thành chunk. Phần đó chỉ gồm tên cơ quan, quốc hiệu, số hiệu, ngày ban hành và dòng "(Ban hành) kèm theo …" thì cho qua, kèm cảnh báo `appendix_preface`; có chữ khác thì là lỗi chặn `appendix_preface`. Số hiệu ở dòng "kèm theo" khác văn bản mẹ, và khác văn bản gốc mà văn bản mẹ hợp nhất, thì là lỗi chặn `appendix_parent_mismatch`. Hai lỗi này xử lý như FR-008. Văn bản mẹ bị chặn thì phụ lục MUST bị chặn theo, vì chunk phụ lục mang `doc_id` của văn bản mẹ; phụ lục bị chặn thì văn bản mẹ vẫn ra chunk, kèm cảnh báo `appendix_blocked`.
- **FR-035**: Chỗ kho thiếu căn cứ MUST được nêu ra, không để im lặng (chủ dự án duyệt 2026-12-26). (a) Văn bản đã có chunk, mà một văn bản sửa đổi, bổ sung, thay thế hoặc bãi bỏ nó chưa có chunk (chưa tải, bị chặn, chờ OCR) và kho chưa có VBHN gộp văn bản đó: cảnh báo `amender_not_ingested` trong IngestReport, nêu hai số hiệu, lý do chưa nhập, ngày hiệu lực nếu biết. Nhận ra từ `relations.jsonl` và từ dòng danh mục có `role = Sửa đổi`, lấy các số hiệu sau "Liên quan:" ở cột `notes`; dòng `Sửa đổi` không ghi văn bản bị sửa thì liệt kê riêng, không đoán. (b) Quan hệ `amends` hoặc `replaces` đã duyệt có chữ mới chưa áp dụng tại ngày chạy, mà kho không có chunk nào mang chữ đang áp dụng ở vị trí giao nhau (research R14): cảnh báo `current_text_missing`; khi truy xuất, chunk `sap_hieu_luc` đó MUST mang cờ `thieu_ban_hien_hanh`. Nội dung bổ sung mới (`supplements`) không có bản trước nên không tính là thiếu. Hai cảnh báo không chặn văn bản nào.

### Key Entities

- **Chunk v2**: đơn vị truy xuất có định danh vị trí (Điều/Khoản/Điểm), hiệu lực, nguồn, cha–con.
- **ContractRequirement**: liên kết loại hợp đồng → các điều luật quy định nội dung, hình thức, điều kiện, kèm mức độ bắt buộc.
- **IngestReport**: số liệu sau ingest (số chunk theo loại, trùng, chặn, thiếu trường).
- **WorkItem**: một văn bản đang đi qua B1–B5 (`xu_ly/{id}/`): bước hiện tại, file trung gian, cờ cần duyệt.
- **ReviewQueue**: danh sách giá trị/quan hệ bị gắn cờ, kèm lý do và câu trích, chờ người duyệt.
- **PrecedentBundle**: gói trả về khi một chunk án lệ khớp: thẻ, Nội dung án lệ, Nhận định, Quyết định (và Nội dung vụ án khi cần).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 chunk chỉ là tiêu đề; 0 chunk trùng nguyên văn cùng thời gian hiệu lực trong `legal_chunks_v2` (data-model §12).
- **SC-002**: 100% chunk lao động có hiệu lực, định danh và `source_url`; 100% chunk có nhãn Điều có `article_title`.
- **SC-003**: Trên bộ câu hỏi văn bản đã bị thay (E8), tỷ lệ trích văn bản hết hiệu lực (stale rate) với `as_of` hôm nay bằng 0.
- **SC-004**: Độ phủ Điều top-5 trên bộ golden retrieval lao động (câu đủ ý) không giảm so với baseline (43/45 trước v2). Đo cả dense và dense + sparse, thêm bộ câu ngắn của spec 003 FR-009; bộ câu ngắn chưa có baseline nên lần đầu chỉ ghi số đo (#98).
- **SC-005**: Lô thử 5 văn bản (User Story 0) đi hết B1–B4 không cần thao tác tay ngoài B3 và B5; báo cáo bắt đúng mọi ca cài sẵn.
- **SC-006**: 0 giá trị `method = agent` vào `manifest.jsonl` mà không có câu trích đã kiểm và `verified_by`.
- **SC-007**: Trên các Điều dài của kho lao động, cách chia của FR-006 không làm giảm độ phủ Điều top-5 so với gom các Khoản liền nhau tới `CHUNK_MAX_CHARS` (đo bằng `be/eval/run_retrieval.py`); 0 chunk cắt giữa Khoản khi Khoản không dài hơn `CHUNK_MAX_CHARS`; Khoản dài hơn chỉ được cắt ở ranh giới điểm hoặc câu (FR-006).
- **SC-008**: 100% án lệ nhập vào có đủ 8 mục bắt buộc (mọi mục ở data-model §10 trừ "Vị trí nội dung án lệ", án lệ đời đầu không có) hoặc bị dừng có lý do; 100% truy xuất án lệ trả đủ gói; 0 chunk Nội dung án lệ bị chia.
- **SC-009**: Mọi ca trong `be/tests/regressions/parser_v1_cases.json` qua khi các hàm v2 tương ứng đã có.
- **SC-010**: 100% ký tự khác khoảng trắng của mỗi văn bản thuộc một nút hoặc một vùng `excluded_ranges`; 0 chunk chứa khối Nơi nhận hoặc chữ ký của văn bản.

## Assumptions

- Phạm vi đợt này: lao động và `chung/` liên quan; hôn nhân gia đình, đất đai ingest khi đội crawl nộp đạt spec 001. Án lệ: toàn bộ án lệ dân sự và 2 án lệ hành chính về đất đai (spec 001 FR-023), nhập sau văn bản lao động.
- Giải đáp vướng mắc và bản án công bố nhập sau án lệ (đợt sau, T052–T055). Bảng rủi ro hợp đồng (loại hợp đồng, loại điều khoản → căn cứ luật, án lệ, giải đáp) là dữ liệu nhóm tự lập, chủ dự án duyệt, không qua B1–B5; schema làm ở spec của UC rà soát hợp đồng.
- Bộ so tình huống án lệ (dùng chung cho sinh giả thuyết, rà soát và soạn hợp đồng) thuộc spec của các UC đó; spec này chỉ chuẩn bị dữ liệu (`precedent.yeu_to_quyet_dinh`, gói truy xuất).
- BGE-M3 dense giữ làm mặc định; hybrid vẫn tắt trừ khi đo lại tốt hơn.
- Danh sách điều luật mang thẻ `contract_types` do chủ dự án duyệt.
- Quan hệ sửa đổi cấp Điều được ghi vào `relations.jsonl` từ đợt này (spec 001); áp hiệu lực cấp Điều vào `valid_from`/`valid_to` của chunk theo các quan hệ đã duyệt.
- Văn bản tải tay; không có API nguồn. B3 do agent trong IDE làm, không gọi API model.
- Truy xuất theo liên kết (đi thêm một bước qua `cross_refs` và `relations.jsonl`) làm sau, ở đợt truy xuất: giới hạn số chunk, vẫn lọc `as_of`, sau công tắc mặc định tắt, chỉ bật khi đo có lợi trên bộ câu hỏi cần nhiều văn bản. Chưa dùng cơ sở dữ liệu đồ thị (chủ dự án chốt 2026-12-25).
