# Feature Specification: Ingestion v2 — hiệu lực, định danh, chunk có ngữ cảnh

**Feature Branch**: `002-ingestion-v2`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Sửa pipeline ingestion để đọc manifest v2: đưa hiệu lực (valid_from, valid_to, status) và định danh (tên chính thức, số hiệu, source_url) vào từng chunk và payload Qdrant; đưa tiêu đề Điều vào nội dung chunk, gộp chunk chỉ có tiêu đề; tách đến cấp điểm; giữ bảng; khử trùng lặp; lọc truy xuất theo as_of."

Nguồn: Doc_for_v2 file 2 (12 vấn đề, mục ưu tiên v2), file 3 (D1–D4, D7), file 4 v1.1 (mục 10: quy trình), file 5 (S14);
chuẩn dữ liệu và schema: spec 001.

## Quy trình từ file tải tay tới manifest (chủ dự án chốt 2026-12-21)

Văn bản được **tải tay** (các cổng chính thống chặn tải tự động). Người tải chỉ làm việc với `Data/danh_muc/catalog.csv` và
`Data/nhap/{id}/` (`id` = mã dòng trong danh mục). Dữ liệu nằm ngoài repo, trong `Data/` cạnh repo (`danh_muc/`, `nhap/`, `xu_ly/`, `van_ban/`; `be/data_paths.py`; spec 001, Assumptions). Mọi bước sau đó tự động, trừ bước duyệt:

| Bước | Ai | Việc | Ra |
|---|---|---|---|
| B1 Nhận file | Code | Khớp `nhap/{id}` với dòng danh mục; `file_sha256`, loại bản trùng; `.doc` → `.docx` (giữ gốc); PDF: kiểm lớp chữ; sinh `doc_id` từ `official_number`; đặt tên | bản chép đã đặt tên và `intake.json` trong `xu_ly/{id}/` |
| B2 Tách cấu trúc | Code | Phần/Chương/Mục/Điều/Khoản/Điểm; bảng Markdown; tách chú thích VBHN; trích sẵn các trường có quy luật (số hiệu, dòng "…, ngày … tháng … năm …", cơ quan ban hành) | `xu_ly/{id}/text.md` (toàn văn bản chữ, nơi agent chép câu trích), `structure.json`, giá trị `method = file_text` |
| B3 Đề xuất | Agent (Gemini trong Antigravity; Claude làm được cùng định dạng) | Đọc phần đầu văn bản, trang nguồn đã lưu, chú thích, điều khoản thi hành; đề xuất các trường còn thiếu và quan hệ, **mỗi giá trị kèm câu trích nguyên văn** | `xu_ly/{id}/proposed.meta.json`, `proposed.relations.jsonl` (`method = agent`) |
| B4 Kiểm | Code | JSON Schema (spec 001); câu trích có trong file nguồn và khớp giá trị; checklist file 4 mục 10; so văn bản ↔ trang nguồn ↔ danh mục | `xu_ly/{id}/report.md` + `report.json`, hàng đợi duyệt |
| B5 Duyệt | Người (khác người tải) | Xem báo cáo, sửa/chấp nhận mục bị gắn cờ, điền `verified_by` | `.meta.json`, `manifest.jsonl`, `relations.jsonl`; danh mục `da_duyet` |

Sau B5, ingestion (các User Story dưới đây) đọc `manifest.jsonl`, `relations.jsonl` và tách chunk.

## User Scenarios & Testing *(mandatory)*

### User Story 0 - Xử lý một lô văn bản tải tay tới hàng đợi duyệt (Priority: P1)

Người tải thả docx và trang nguồn đã lưu vào `nhap/{id}/`, đổi `download_status = da_tai`. Chạy quy trình: B1, B2, B4
chạy bằng code; B3 do agent làm theo lời giao việc; người duyệt chỉ xem các mục bị gắn cờ.

**Why this priority**: Đây là cửa vào của mọi dữ liệu; làm tay từng trường là nguồn của lỗi dữ liệu lao động hiện tại (#3).

**Independent Test**: Lô thử 5 văn bản (1 VBHN có chú thích, 1 nghị định có phụ lục, 1 chỉ có PDF có lớp chữ, 1 file `.doc`,
1 bản trùng); chạy B1–B4; báo cáo nêu đúng: bản trùng bị loại, `.doc` được chuyển, PDF không qua OCR, chú thích tách khỏi
nội dung, mọi giá trị agent có câu trích được kiểm.

**Acceptance Scenarios**:

1. **Given** `nhap/LD-02/` có docx và `__nguon.html`, **When** chạy B1, **Then** bản chép được đặt tên `145_2020_ND-CP__…docx` trong `xu_ly/LD-02/` (B5 chép vào `van_ban/lao_dong/nghi_dinh/`), `doc_id = 145_2020_ND-CP`, file gốc trong inbox không bị sửa.
2. **Given** `nhap/{id}/` thiếu bản lưu trang nguồn, **When** chạy B1, **Then** văn bản dừng ở B1 với lỗi "thiếu trang nguồn".
3. **Given** agent đề xuất `valid_from` với câu trích không có trong trang nguồn, **When** chạy B4, **Then** giá trị bị loại và văn bản vào hàng đợi duyệt.
4. **Given** số hiệu trong văn bản khác `official_number` trong danh mục, **When** chạy B4, **Then** báo cáo gắn cờ "lệch danh mục".
5. **Given** chạy lại B1–B4 trên cùng inbox, **Then** kết quả giống hệt, không nhân đôi file hay dòng.

---


### User Story 1 - Không trích dẫn quy định hết hiệu lực (Priority: P1)

Người dùng hỏi một câu về lao động kèm thời điểm (hoặc mặc định hôm nay). Hệ thống chỉ truy xuất các đoạn có hiệu lực
tại thời điểm đó; văn bản đã bị thay vẫn có trong kho nhưng không được dùng như đang có hiệu lực.

**Why this priority**: Vấn đề "Chặn" số 1–2 của file 2; sai thời điểm không nhận ra được bằng mắt.

**Independent Test**: Bộ câu hỏi rơi vào văn bản đã bị thay (BLLĐ 2012, NĐ 12/2022); với `as_of` hôm nay không có đoạn
nào của văn bản cũ trong top-k; với `as_of` trước ngày thay thì có.

**Acceptance Scenarios**:

1. **Given** NĐ 12/2022 có `valid_to = 2026-09-09`, **When** truy xuất với `as_of = 2026-12-20`, **Then** không trả đoạn nào của NĐ 12/2022.
2. **Given** cùng câu hỏi với `as_of = 2025-06-01`, **When** truy xuất, **Then** đoạn của NĐ 12/2022 được phép xuất hiện.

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

1. **Given** Điều có tiêu đề và 3 khoản, **When** ingest, **Then** không có chunk nào chỉ chứa dòng tiêu đề; mỗi chunk khoản có `parent_chunk_id`.
2. **Given** một văn bản có số Điều nhảy ngược mà notes không giải thích, **When** ingest, **Then** văn bản bị chặn và có báo cáo.

---

### User Story 4 - Gắn thẻ điều luật quy định nội dung bắt buộc của hợp đồng (Priority: P2)

Các điều quy định nội dung bắt buộc (ví dụ Điều 21 BLLĐ 2019, Điều 398 BLDS 2015) mang thẻ `contract_types`; truy xuất được
checklist theo loại hợp đồng (D7), phục vụ spec 007 và 011.

**Independent Test**: Truy vấn theo `contract_types = hd_lao_dong` trả đúng các điều đã gắn thẻ.

**Acceptance Scenarios**:

1. **Given** loại `hd_lao_dong`, **When** lấy checklist, **Then** có Điều 21 BLLĐ 2019 kèm các khoản nội dung.

### Edge Cases

- Điều bị sửa ở thời điểm khác văn bản: `valid_from/valid_to` cấp chunk ghi đè cấp văn bản.
- VBHN và văn bản gốc cùng có trong kho: VBHN ưu tiên khi truy xuất (file 5, S5); không nhân đôi top-k.
- Văn bản `chua_co_hieu_luc`: không dùng cho `as_of` trước ngày hiệu lực.
- Collection cũ `legal_chunks` phải giữ nguyên để so sánh (không ghi đè).
- Re-ingest nhiều lần cho cùng kết quả (id xác định).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Ingestion MUST đọc văn bản từ `manifest.jsonl` (spec 001) thay vì suy metadata từ tên thư mục/tên file; bỏ `status = in_force` gán cứng.
- **FR-002**: Mỗi chunk MUST đạt `contracts/chunk.schema.json` của spec 001 (chunk_id dạng `{doc_id}#d{dieu}k{khoan}p{diem}`, article_title, parent_chunk_id, valid_from, valid_to, has_table, groups, domain, contract_types, content_hash, char_start/char_end, cross_refs).
- **FR-003**: Payload Qdrant MUST chứa các trường cần lọc và trích dẫn: hiệu lực, định danh, nguồn, article_title, groups, contract_types.
- **FR-004**: Truy xuất MUST nhận tham số `as_of` và chỉ trả chunk có `valid_from ≤ as_of` và (`valid_to` rỗng hoặc `valid_to ≥ as_of`).
- **FR-005**: Nội dung đưa cho LLM MUST có tiêu đề Điều (và tên Chương/Mục nếu có); chunk chỉ có tiêu đề MUST được gộp.
- **FR-006**: Parser MUST tách đến cấp Điểm khi Điều/Khoản vượt ngưỡng độ dài, và giữ bảng ở dạng có cấu trúc.
- **FR-007**: Ingestion MUST khử trùng theo `content_hash` và `file_sha256`; VBHN và văn bản gốc không cùng chiếm top-k cho cùng một quy định.
- **FR-008**: Ingestion MUST kiểm tra cấu trúc (số Điều/Khoản/Điểm tăng liên tục) và chặn văn bản vi phạm không có giải thích.
- **FR-009**: Ingestion MUST ghi vào collection mới (ví dụ `legal_chunks_v2`) với checksum, không thay đổi collection cũ.
- **FR-010**: Hệ thống MUST lưu danh sách điều luật gắn `contract_types` dạng dữ liệu được duyệt, truy xuất được theo loại hợp đồng.
- **FR-011**: Router miền MUST không cắt mất tài liệu của câu hỏi liên miền (lao động + dân sự chung) [NEEDS CLARIFICATION: bỏ lọc miền cứng, hay giữ lọc mềm bằng điểm cộng?]
- **FR-012**: B1 MUST nhận file từ `Data/nhap/{id}/`, khớp với dòng `id` của `catalog.csv`, và không sửa file trong inbox. Thiếu docx (hoặc PDF khi không có bản chữ) hoặc thiếu bản lưu trang nguồn thì dừng ở B1.
- **FR-013**: B1 MUST chuyển `.doc` sang `.docx` (giữ file gốc), kiểm PDF có lớp chữ (có: trích bằng code, `text_source = pdf_text`; không: `text_source = ocr`, chuyển spec 009), sinh `doc_id` từ `official_number` theo quy tắc spec 001 và đặt tên, đặt thư mục theo spec 001.
- **FR-014**: B2 MUST tách cấu trúc bằng code, không gọi LLM; trích sẵn bằng code các trường có quy luật (số hiệu, ngày ban hành, cơ quan ban hành) với `method = file_text` và câu trích.
- **FR-015**: B3 MUST chạy được bởi agent trong IDE (Gemini trong Antigravity) mà không cần khóa API: lời giao việc chuẩn là skill `.Agent/skills/intake-b3/SKILL.md` (gọi `intake-b3 <id>`); agent chỉ ghi vào `xu_ly/{id}/proposed.*`, không ghi `manifest.jsonl`, `relations.jsonl` hay file trong thư mục lĩnh vực.
- **FR-016**: B4 MUST kiểm theo spec 001 (schema, câu trích, quan hệ) và đối chiếu ba nguồn: nội dung văn bản, trang nguồn đã lưu, dòng danh mục; mọi chỗ lệch vào hàng đợi duyệt kèm lý do. B4 tính `relation_id` cho quan hệ B3 đề xuất; câu trích của quan hệ phải chứa số hiệu văn bản kia, và `effective_from` bằng ngày trong câu trích, hoặc bằng `valid_from` đã kiểm của văn bản source khi câu không có ngày.
- **FR-017**: B5 MUST là bước duy nhất ghi `.meta.json`, `manifest.jsonl`, `relations.jsonl` và đổi `download_status = da_duyet`; người duyệt khác người tải.
- **FR-018**: B1, B2, B4 MUST chạy offline (không mạng, không model, không khóa API), xác định (cùng đầu vào → cùng kết quả) và chạy lại an toàn.

### Key Entities

- **Chunk v2**: đơn vị truy xuất có định danh vị trí (Điều/Khoản/Điểm), hiệu lực, nguồn, cha–con.
- **ContractRequirement**: liên kết loại hợp đồng → các điều luật quy định nội dung bắt buộc.
- **IngestReport**: số liệu sau ingest (số chunk theo loại, trùng, chặn, thiếu trường).
- **WorkItem**: một văn bản đang đi qua B1–B5 (`xu_ly/{id}/`): bước hiện tại, file trung gian, cờ cần duyệt.
- **ReviewQueue**: danh sách giá trị/quan hệ bị gắn cờ, kèm lý do và câu trích, chờ người duyệt.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 chunk chỉ là tiêu đề; 0 chunk trùng nguyên văn trong `legal_chunks_v2`.
- **SC-002**: 100% chunk lao động có hiệu lực, định danh và `source_url`; 100% chunk có nhãn Điều có `article_title`.
- **SC-003**: Trên bộ câu hỏi văn bản đã bị thay (E8), tỷ lệ trích văn bản hết hiệu lực (stale rate) với `as_of` hôm nay bằng 0.
- **SC-004**: Độ phủ Điều top-5 trên bộ golden retrieval lao động không giảm so với baseline (43/45 trước v2).
- **SC-005**: Lô thử 5 văn bản (User Story 0) đi hết B1–B4 không cần thao tác tay ngoài B3 và B5; báo cáo bắt đúng mọi ca cài sẵn.
- **SC-006**: 0 giá trị `method = agent` vào `manifest.jsonl` mà không có câu trích đã kiểm và `verified_by`.

## Assumptions

- Phạm vi đợt này: lao động và `chung/` liên quan; hôn nhân gia đình, đất đai ingest khi đội crawl nộp đạt spec 001.
- BGE-M3 dense giữ làm mặc định; hybrid vẫn tắt trừ khi đo lại tốt hơn.
- Danh sách điều luật mang thẻ `contract_types` do chủ dự án duyệt.
- Quan hệ sửa đổi cấp Điều được ghi vào `relations.jsonl` từ đợt này (spec 001); áp hiệu lực cấp Điều vào `valid_from`/`valid_to` của chunk theo các quan hệ đã duyệt.
- Văn bản tải tay; không có API nguồn. B3 do agent trong IDE làm, không gọi API model.
