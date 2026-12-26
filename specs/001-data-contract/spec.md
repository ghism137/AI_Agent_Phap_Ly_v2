# Feature Specification: Hợp đồng dữ liệu luật v2 (data contract)

**Feature Branch**: `001-data-contract`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Chuẩn hóa ranh giới giữa đội crawl (người khác làm) và hệ thống: mọi văn bản luật đi vào ingestion phải theo chuẩn file 4 (thư mục, tên file, metadata cấp văn bản, manifest.jsonl); có bộ kiểm tra tự động chặn dữ liệu sai; chuyển bộ dữ liệu lao động đã crawl (Data_Raw_n_Processing, release phase1) sang chuẩn này."

Nguồn: Doc_for_v2 file 4 (mục 3, 9, 10), file 2 (vấn đề 1, 2, 5, 6, 7), file 3 (D1, D2, D5).

**Sửa đổi so với file 4 (chủ dự án chốt 2026-12-21):** spec này và các JSON Schema trong `contracts/` **thay thế file 4
mục 9** làm chuẩn metadata; file 4 giữ danh mục văn bản (mục 5–8) và quy tắc nguồn (mục 2). Các điểm mới: quan hệ sửa đổi
cấp Điều (`relations.jsonl`), hiệu lực từng phần, chú thích VBHN tách khỏi nội dung, nguồn gốc và bằng chứng cho từng
trường quan trọng, bản lưu trang nguồn (chỉ trường hợp đặc biệt, FR-013), quy tắc `chunk_id`, bảng dạng Markdown, docx là bản xử lý
bắt buộc (PDF không bắt buộc).

**Sửa đổi 2026-12-22 (chủ dự án chốt):** án lệ là loại tài liệu riêng, không phải văn bản quy phạm pháp luật: danh mục
riêng `an_le.csv`, metadata riêng (`precedent.schema.json`), lấy toàn bộ án lệ thuộc 4 loại án dân sự và 2 án lệ hành chính về đất đai (FR-022 đến FR-025).
Cùng nhóm "tài liệu xét xử" (không phải văn bản quy phạm) còn giải đáp vướng mắc của TANDTC (`giai_dap.csv`, FR-026) và
bản án đã công bố chọn lọc (`ban_an.csv`, FR-027); phần bản án/quyết định dùng chung một schema (`court-decision.schema.json`)
cho bản án công bố và nguồn của án lệ. Mỗi loại một tiền tố mã riêng (FR-028).
Locator thêm Điều có chữ `đ` (`d12dd`), khoảng Khoản/điểm cho chunk chia theo ngữ nghĩa (`d36k2-k4`) và vị trí trong án lệ
(`al-…`) (FR-020).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Đội crawl nộp lô văn bản và nhận kết quả kiểm tra (Priority: P1)

Người crawl đặt văn bản vào `Data/van_ban/` theo chuẩn thư mục, tên file và `*.meta.json`, rồi chạy bộ kiểm tra. Bộ kiểm tra
trả danh sách lỗi cụ thể theo từng file (thiếu trường, sai enum, sai quy tắc tên, nguồn ngoài danh sách, trùng hash,
doc_id trùng) và chỉ ghi các văn bản đạt vào `manifest.jsonl`.

**Why this priority**: Crawl do người khác làm; đây là điểm bàn giao duy nhất. Không có nó, dữ liệu sai đi thẳng vào index.

**Independent Test**: Chuẩn bị một thư mục mẫu gồm văn bản đạt và văn bản cài lỗi từng loại; chạy kiểm tra; mọi lỗi cài
sẵn được báo đúng loại, văn bản đạt vào manifest.

**Acceptance Scenarios**:

1. **Given** một `*.meta.json` thiếu `valid_from`, **When** chạy kiểm tra, **Then** file bị từ chối với thông báo nêu đúng trường thiếu.
2. **Given** `source_url` thuộc thuvienphapluat.vn, **When** chạy kiểm tra, **Then** file bị từ chối vì nguồn không được phép.
3. **Given** hai file cùng `file_sha256`, **When** chạy kiểm tra, **Then** file thứ hai bị từ chối là bản trùng.
4. **Given** lô hợp lệ, **When** chạy kiểm tra, **Then** `manifest.jsonl` có đúng một dòng cho mỗi văn bản, chạy lại không đổi kết quả.

---

### User Story 2 - Chuyển dữ liệu lao động hiện có sang chuẩn v2 (Priority: P1)

File lao động tải ở đợt trước, sau khi được đánh giá là dùng được (spec 002, T044), được đưa vào
`Data/van_ban/lao_dong/` (và `chung/` khi dùng chung) với metadata cấp văn bản theo file 4. Trường không có bằng chứng từ
nguồn thì để trống và bị đánh dấu "cần bổ sung", không điền giá trị giả.

**Why this priority**: Lao động là lĩnh vực demo trước; dữ liệu đã có nhưng chưa theo chuẩn.

**Independent Test**: Chạy bộ chuyển đổi rồi chạy bộ kiểm tra của Story 1; báo cáo cho biết bao nhiêu văn bản đạt, bao
nhiêu thiếu trường nào.

**Acceptance Scenarios**:

1. **Given** văn bản có `issued_date = 2020-01-01` không có bằng chứng nguồn, **When** chuyển đổi, **Then** giá trị bị bỏ và văn bản vào danh sách cần bổ sung.
2. **Given** văn bản có tiêu đề "Văn bản 02/2025/NĐ-CP" hoặc chứa "(mock)", **When** chuyển đổi, **Then** văn bản không được đánh dấu đạt.
3. **Given** BLLĐ hợp nhất (VBPLHN2026), **When** chuyển đổi, **Then** `doc_id`, `official_number`, `is_consolidated`, `consolidates` đúng theo file 4, năm ban hành không bị gán 2026.

---

### User Story 3 - Báo cáo độ phủ danh mục (Priority: P2)

Chủ dự án xem báo cáo: với danh mục văn bản P0/P1/P2 của file 4 mục 5–8, văn bản nào đã có trong manifest, văn bản nào
còn thiếu, văn bản nào là bản cũ (đã bị thay).

**Why this priority**: Giúp giao việc cho đội crawl và biết khi nào đủ dữ liệu để đánh giá.

**Independent Test**: Chạy báo cáo trên manifest hiện có; danh sách thiếu khớp cột "Repo" của file 4.

**Acceptance Scenarios**:

1. **Given** manifest không có NĐ 158/2025, **When** chạy báo cáo, **Then** văn bản hiện ở nhóm "thiếu, P0".

---

### User Story 4 - Quan hệ sửa đổi cấp Điều và hiệu lực từng phần, có bằng chứng (Priority: P1)

Người xử lý (hoặc agent, ví dụ Gemini trong Antigravity) đọc chú thích của văn bản hợp nhất và điều khoản thi hành của văn
bản sửa đổi, ghi mỗi quan hệ thành một dòng `relations.jsonl` kèm câu trích nguyên văn làm bằng chứng. Bộ kiểm tra đối
chiếu bằng chứng với file nguồn; quan hệ không có bằng chứng khớp bị loại. Hiệu lực của từng Điều/Khoản tại một ngày
được suy ra từ các quan hệ này.

**Why this priority**: Tra luật tại thời điểm xảy ra việc (constitution, lọc `as_of`) cần biết Điều nào bị sửa và từ ngày
nào; quan hệ cấp văn bản không đủ. Bằng chứng bắt buộc để không lặp lại lỗi ngày giả (#3).

**Independent Test**: Lấy một VBHN có chú thích (ví dụ BLLĐ hợp nhất); ghi tay 3 quan hệ đúng và 2 quan hệ có bằng chứng
bịa; chạy kiểm tra; 3 quan hệ đạt, 2 bị loại với lý do "bằng chứng không có trong nguồn".

**Acceptance Scenarios**:

1. **Given** chú thích "[3] Khoản này được sửa đổi theo khoản 2 Điều 1 Luật số X, có hiệu lực từ ngày 01/01/2025", **When** ghi quan hệ, **Then** có một dòng `amends` với `target_locator` là Khoản đó, `effective_from = 2025-01-01`, bằng chứng là câu chú thích.
2. **Given** một quan hệ có `evidence` không xuất hiện (sau chuẩn hóa NFC và khoảng trắng) trong file được nêu, **When** chạy kiểm tra, **Then** quan hệ bị loại.
3. **Given** văn bản `status = het_hieu_luc_mot_phan` không có quan hệ `repeals`/`replaces`/`amends` nào nhắm vào một Điều/Khoản cụ thể, **When** chạy kiểm tra, **Then** báo cáo có cảnh báo thiếu quan hệ, văn bản không bị chặn vì lý do này.
4. **Given** nội dung Khoản chứa dấu chú thích `[3]`, **When** tách chunk, **Then** `content` không còn `[3]`, chú thích nằm trong trường `footnotes` của chunk.

### Edge Cases

- Văn bản thuộc nhiều lĩnh vực: phải nằm ở `chung/`, `groups` ghi đủ mã nhóm; cùng doc_id ở hai thư mục bị từ chối.
- Phụ lục, mẫu biểu: có `parent_doc_id`; doc_id dạng `{so_hieu}__mau01`.
- File `.doc` cũ hoặc PDF scan: được nhận kèm ghi chú, báo cho đội xử lý.
- Unicode tổ hợp và dựng sẵn: chuẩn hóa NFC trước khi băm và so khớp.
- `status_checked_at` quá 30 ngày trước ngày ingest: cảnh báo.
- VBHN thiếu `consolidated_through`: từ chối.
- Điều được bổ sung có chữ (Điều 10a): `chunk_id` dạng `#d10a`; Điều 12đ: `#d12dd`. Điểm "đ": `pdd`.
- Án lệ bị bãi bỏ hoặc thay thế: giữ trong kho, `status = het_hieu_luc_toan_bo`, `valid_to` = ngày bãi bỏ, `precedent.bai_bo_boi` ghi quyết định.
- Một án lệ thuộc nhiều lĩnh vực: `precedent.linh_vuc` ghi đủ; `domain` theo quy tắc văn bản nhiều lĩnh vực (`chung`).
- Chỉ có PDF, có lớp chữ: trích chữ bằng code, `text_source = pdf_text`, không OCR. PDF scan (không có lớp chữ): `text_source = ocr`, chuyển spec 009, gắn cờ cần duyệt.
- Giá trị do agent trích (`method = agent`) có bằng chứng khớp vẫn chỉ là đề xuất cho tới khi có `verified_by`.
- Một Khoản bị sửa nhiều lần: mỗi lần một quan hệ; hiệu lực tại một ngày lấy quan hệ có `effective_from` gần nhất không sau ngày đó.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST định nghĩa schema metadata cấp văn bản đúng file 4 mục 9 (tên trường, kiểu, bắt buộc, enum `doc_type`, `status`, `domain`, `source_site`, `contract_types`).
- **FR-002**: Hệ thống MUST kiểm tra quy tắc thư mục và tên file theo file 4 mục 3 (`{so_hieu_chuan}__{ten_ngan}[__{hau_to}].{ext}`, chỉ ASCII).
- **FR-003**: Hệ thống MUST chỉ nhận `source_url` thuộc nguồn chính thống: tên miền `.gov.vn` (kể cả cổng của tỉnh, thành phố, sở, ngành) hoặc `chinhphu.vn`, cùng `vbpl.vn` và `quochoi.vn` (file 4 mục 2; chủ dự án chốt 2026-12-23), và ghi `source_tier` tương ứng. Nguồn bậc 1 giữ như file 4, gồm cả Cổng Pháp luật quốc gia `phapluat.gov.vn` (`source_site = phapluat`); không nhận dự thảo đăng trên cổng này; mọi cổng `.gov.vn` khác là bậc 2, cổng không thuộc nhóm có mã riêng ghi `source_site = gov_khac`. Bậc theo mã: `vbpl`, `phapluat`, `vanban_chinhphu`, `congbao`, `anle_toaan`, `congbobanan` là 1; `quochoi`, `bo_nganh`, `gov_khac`, `co_quan_nn` là 2; `toaan` là 1 với giải đáp vướng mắc, 2 với loại khác. Văn bản do địa phương đăng lại MUST được kiểm đúng số hiệu và ngày ban hành. Trang của cơ quan nhà nước không dùng tên miền `.gov.vn` chỉ được nhận khi chủ dự án duyệt từng tên miền, ghi `source_site = co_quan_nn`; đã duyệt 2026-12-23: `tapchitoaan.vn` (tạp chí của Tòa án nhân dân tối cao), `kiemsatcaobang.vn` (Viện kiểm sát nhân dân tỉnh Cao Bằng). Trang tư nhân không được nhận; ngoại lệ đã duyệt từng dòng phải có cờ "KIỂM LINK"; danh sách domain nằm trong một file cấu hình duy nhất dùng chung với tính năng tra cứu web (spec 008): `be/config/legal_sources.json` giữ tên miền, mã nguồn và bậc, chỉ `be/intake/legal_sources.py` đọc file này. So tên miền theo host của link (đúng tên miền hoặc tên miền con), chỉ nhận `https`; bước B4 kiểm tên miền (chủ dự án chốt 2026-12-25). Ngoại lệ: link `http` được nhận khi tên miền thuộc danh sách trên và dòng danh mục có cờ "KIỂM LINK" do chủ dự án duyệt, vì cổng đó không có bản `https`; người duyệt MUST đối chiếu số hiệu, ngày và nội dung file với một bản khác (chủ dự án chốt 2026-12-25; đã duyệt: `GD-01-2018`).
- **FR-004**: Hệ thống MUST tính lại `file_sha256` và đối chiếu với metadata; từ chối file trùng hash hoặc trùng doc_id.
- **FR-005**: Hệ thống MUST phát hiện giá trị giữ chỗ/giả: tiêu đề dạng "Văn bản <số hiệu>", chữ "mock", ngày không có bằng chứng; văn bản như vậy không được đánh dấu đạt.
- **FR-006**: Hệ thống MUST ghi `manifest.jsonl` một cách xác định (cùng đầu vào → cùng nội dung) và chỉ chứa văn bản đạt.
- **FR-007**: Hệ thống MUST xuất báo cáo kiểm tra đọc được bởi người (theo file, theo loại lỗi) và máy (JSON).
- **FR-008**: Hệ thống MUST cung cấp bộ chuyển đổi một chiều từ release lao động hiện có sang chuẩn v2, không ghi đè dữ liệu gốc.
- **FR-009**: Danh mục văn bản cần tải MUST lưu ở `Data/danh_muc/catalog.csv` (CSV UTF-8 có BOM, mở được bằng Excel/Google Sheets), mỗi dòng một văn bản với mã dòng cố định (`LD-01`, `HN-03`, `DD-12`, `CH-05`); cột: `id`, `title`, `official_number`, `doc_id` (máy sinh từ số hiệu), `domain`, `groups`, `role`, `priority`, `verify`, `status` (tình trạng hiệu lực, người tải chép từ trang nguồn; chưa xác định được thì ghi `chua_xac_dinh`, không để trống), `download_status` (`chua_tim`, `da_tim_link`, `da_tai`, `da_duyet`, `bo_qua`), `source_url`, `source_site`, `assignee` (tên hoặc mã mà nhóm nhận ra), `notes`. Đây là nơi duy nhất ghi link nguồn trước khi tải; bảng ở file 4 mục 5–8 chỉ để đọc. Hệ thống MUST có báo cáo độ phủ từ danh mục này.
- **FR-010**: Bộ kiểm tra MUST chạy được độc lập với backend (đội crawl dùng mà không cần Qdrant, model hay khóa API).
- **FR-011**: `verified_by` MUST có giá trị trước khi văn bản được nhận vào ingestion.
- **FR-012**: Bản xử lý MUST là docx (`.doc` chuyển sang docx ở bước xử lý, giữ file gốc). PDF gốc KHÔNG bắt buộc; chỉ tải khi văn bản không có docx. Với PDF, hệ thống MUST tự kiểm có lớp chữ: có thì trích bằng code (không OCR), không có thì ghi `text_source = ocr` và gắn cờ. Ngoại lệ (chủ dự án chốt 2026-12-25): lớp chữ do máy khác OCR đè lên ảnh scan (`scan_co_chu`) hoặc vỡ font (`loi_font`) MUST NOT được dùng, xử lý như PDF không có lớp chữ (spec 002 FR-025).
- **FR-013**: Mỗi văn bản MUST có `source_url` trỏ tới trang chi tiết trên nguồn. Bản lưu trang đó dạng HTML không bắt buộc (chủ dự án chốt 2026-12-23), chỉ lưu làm dữ liệu thô ở trường hợp đặc biệt: trang không có file để tải, nội dung chỉ có trên web; hoặc hai nguồn ghi tình trạng hiệu lực khác nhau. Có bản lưu thì đặt tên `{so_hieu_chuan}__{ten_ngan}__nguon[-n].html` và dùng để đối chiếu `status`, ngày hiệu lực và quan hệ; không có thì quy trình vẫn chạy tiếp.
- **FR-014**: Các trường `official_number`, `issued_date`, `valid_from`, `valid_to`, `status` và mọi quan hệ MUST có nguồn gốc (`provenance`): cách lấy (`source_page`, `file_text`, `human`, `agent`), câu trích nguyên văn làm bằng chứng, file chứa câu đó, tên agent nếu do agent trích. Riêng `status`, `valid_from` (gồm `precedent.ngay_ap_dung` của án lệ), `valid_to` được thay câu trích bằng kết quả kiểm của người duyệt: `method = human`, `source_url` là trang đã mở, `checked_at` là ngày mở. `source_url` của giá trị kiểm theo link MUST thuộc nguồn FR-003, kể cả ngoại lệ đã duyệt của chính dòng đó. `status` lấy từ kết luận của bộ đọc văn bản khi có (FR-029), không có thì từ cột `status` của danh mục. Giá trị lấy từ danh mục MUST được người duyệt mở link xác nhận, trừ `chua_xac_dinh`: giá trị này không khẳng định gì nên không cần `provenance` và không chặn duyệt. `valid_from` lấy từ văn bản kèm câu trích; văn bản không ghi rõ ngày thì người duyệt điền theo link.
- **FR-015**: Bộ kiểm tra MUST đối chiếu bằng chứng: câu trích (chuẩn hóa NFC, gộp khoảng trắng) phải có trong file được nêu, và giá trị phải khớp với câu trích (ngày đọc ra từ câu trích bằng giá trị; số hiệu xuất hiện trong câu). Không khớp thì giá trị bị coi là thiếu. Giá trị kiểm theo link (FR-014) không có câu trích để máy đối chiếu, nên MUST có quyết định của người duyệt; chưa có thì văn bản không được đánh dấu đạt.
- **FR-016**: Báo cáo kiểm tra MUST liệt kê riêng các giá trị `method = agent` để người duyệt xem trước khi điền `verified_by`.
- **FR-017**: Quan hệ giữa văn bản MUST lưu ở `relations.jsonl`, mỗi dòng một quan hệ: loại (`amends`, `supplements`, `repeals`, `replaces`, `guides`, `consolidates`), văn bản và vị trí nguồn, văn bản và vị trí đích (null = cả văn bản), `effective_from`, bằng chứng. Các trường cấp văn bản `amends`, `amended_by`, `replaces`, `replaced_by`, `guides` MUST được sinh từ `relations.jsonl`, không nhập tay riêng.
- **FR-018**: Văn bản `het_hieu_luc_mot_phan` cần có ít nhất một quan hệ `repeals`, `replaces` hoặc `amends` nhắm vào vị trí cụ thể. Thiếu thì báo cáo MUST cảnh báo, không chặn: văn bản vẫn được dùng như còn hiệu lực (FR-029), nhưng hệ thống chưa biết phần nào đã hết.
- **FR-019**: `crawler` và `verified_by` ghi tên hoặc mã mà nhóm nhận ra; bộ kiểm tra không đối chiếu với danh sách thành viên (chủ dự án chốt 2026-12-23). MUST NOT ghi email. Các giá trị này chỉ nằm trong `Data/` (ngoài repo); test, tài liệu và mọi file commit vào repo MUST dùng mã (`m1`, `m2`), không dùng tên thật: repo public.
- **FR-020**: `chunk_id` MUST theo mẫu `{doc_id}#{locator}` với `locator` theo `common.schema.json`: văn bản quy phạm `d{dieu}[k{khoan}][p{diem}]`; số Điều có thể kèm chữ thường (`10a`, Điều 12đ → `12dd`); Khoản chèn cũng vậy (Khoản 1đ → `k1dd`); điểm chuyển ASCII (`đ` → `dd`); chunk gồm nhiều Khoản hoặc điểm liền nhau ghi khoảng (`d36k2-k4`, `d36k2pa-pc`); án lệ `al-{mục}[-d{đoạn}[-d{đoạn}]]`. Một đơn vị bị chia thành nhiều mảnh (câu trong một điểm, đoạn dài của án lệ, câu giải đáp dài) thì mọi mảnh MUST thêm hậu tố `~{n}` đếm từ 1 theo thứ tự trong văn bản (`d12k3pb~1`, `d12k3pb~2`), để `chunk_id` không trùng; `locator` là phần trước dấu `~`, và trích dẫn, quan hệ chỉ dùng `locator`. Chunk MUST ghi `chunk_method` (`structure`, `recursive`, `semantic`); chunk `semantic` ghi thêm `segmenter` (model và tham số). Dấu chú thích bị bỏ khỏi `content` và lưu trong `footnotes`. Bảng lưu trong `content` dạng bảng Markdown, `has_table = true`. Chunk MUST ghi `text_source` (`docx`, `pdf_text`, `ocr`) và `parser_version`.
- **FR-021**: JSON Schema trong `contracts/` (văn bản, quan hệ, chunk, án lệ) MUST là nguồn kiểm tra bằng máy duy nhất; bộ kiểm tra dùng chúng, không chép lại luật trong code.
- **FR-022**: Án lệ MUST là loại tài liệu riêng (`doc_type = an_le`), không xếp cùng văn bản quy phạm: danh mục riêng `Data/danh_muc/an_le.csv`, mã dòng `AL-{số}-{năm}` (`AL-04-2016` = Án lệ 04/2016/AL), cùng định dạng file và các cột như `catalog.csv` (`official_number` = số án lệ, ví dụ `04/2016/AL`; cột `source_site` ghi tên miền `anle.toaan.gov.vn` như các dòng khác của danh mục; trong meta là mã `anle_toaan`, tên miền nằm ở `source_url`) cộng các cột `loai_an`, `linh_vuc` (nhiều giá trị, cách nhau bằng `;`), `ngay_ap_dung`, `old_id` (mã dòng cũ trong `catalog.csv`, nếu có). Án lệ ngoài phạm vi FR-023 đã có trong danh mục cũ giữ dòng với `viec_can_lam = Không tải - bỏ qua` để chủ dự án quyết. Văn bản về án lệ (nghị quyết quy định việc lựa chọn, áp dụng án lệ) vẫn ở `catalog.csv`.
- **FR-023**: Phạm vi án lệ: toàn bộ án lệ đã công bố thuộc loại án `dan_su`, `hon_nhan_gia_dinh`, `kinh_doanh_thuong_mai`, `lao_dong`, kể cả án lệ đã bị bãi bỏ (giữ để tra theo thời điểm). Án lệ hình sự, hành chính không nhận, trừ án lệ hành chính về đất đai được chủ dự án duyệt từng cái: 89/2026/AL, 90/2026/AL (duyệt 2026-12-23, `loai_an = hanh_chinh`). Nguồn bậc 1 của án lệ là trang án lệ của Tòa án nhân dân tối cao (`anle.toaan.gov.vn`, `source_site = anle_toaan`, `source_tier = 1`); quyết định công bố đối chiếu thêm trên Công báo khi có.
- **FR-024**: Meta của án lệ MUST có trường `precedent` đạt `precedent.schema.json`: số án lệ, loại án, lĩnh vực (nhiều giá trị), ngày thông qua, quyết định công bố, ngày áp dụng (= `valid_from`), nguồn án lệ (loại, số, ngày, tòa ra bản án/quyết định gốc), từ khóa, khái quát nội dung, quy định pháp luật liên quan (nối sang `doc_id` và locator khi có trong kho), yếu tố quyết định. Nguồn án lệ và từ khóa là trường bắt buộc vì dùng làm cơ sở cho đề xuất kiểm định. Số án lệ, ngày thông qua, quyết định công bố, ngày áp dụng MUST có `provenance` (FR-014).
- **FR-025**: Tên đương sự, địa chỉ và các chi tiết khác trong án lệ MUST giữ nguyên như bản Tòa án công bố, không che (chủ dự án chốt 2026-12-22): đoạn trích có giá trị áp dụng phải khớp nguyên văn bản gốc. Đi kèm: không làm tính năng tìm theo tên người; test, bộ eval và mọi file commit vào repo chỉ dùng tên giả; log không in nội dung phần vụ án.
- **FR-026**: Giải đáp vướng mắc của TANDTC (công văn, văn bản giải đáp, thông báo kết quả giải đáp trực tuyến) MUST là `doc_type = giai_dap`, danh mục `Data/danh_muc/giai_dap.csv`, mã dòng `GD-{số}-{năm}` (`GD-196-2023` = Công văn 196/TANDTC-PC năm 2023), meta có trường `guidance` đạt `guidance.schema.json`. Số hiệu không có năm thì `doc_id` chèn năm ban hành (`196_2023_TANDTC-PC`). Chỉ nhập các phần dân sự, hôn nhân và gia đình, kinh doanh thương mại, lao động, tố tụng dân sự, thi hành án dân sự; phần hình sự, hành chính giữ trong file nhưng không index. Câu giải đáp viện dẫn điều luật đã hết hiệu lực MUST bị gắn cờ khi kiểm. Nguồn bậc 1: `toaan.gov.vn` (`source_site = toaan`). Đa số giải đáp là PDF scan: `text_source = ocr`; bản chữ OCR MUST được người duyệt đối chiếu từng từ với bản scan, sửa trên bản xử lý (không sửa file gốc), và chỉ được chunk, index sau khi có `verified_by` (chủ dự án chốt 2026-12-23, tự làm phần đối chiếu; với giải đáp, người tải và người duyệt có thể là một). Công văn hướng dẫn một vấn đề đơn lẻ tạm chưa lấy.
- **FR-027**: Bản án đã công bố MUST là `doc_type = ban_an`, danh mục `Data/danh_muc/ban_an.csv`, mã dòng `BA-{nhóm tình huống}-{stt}` (`BA-HN3-01` = bản án thứ nhất của nhóm HN3; `CH` cho hợp đồng, dân sự chung), meta có trường `judgment` đạt `court-decision.schema.json`. `doc_id` = số bản án chuẩn hóa cộng `__TA-{mã tòa}` (`27_2008_DS-ST__TA-HANOI`), vì số bản án chỉ duy nhất trong một tòa. Chỉ chọn bản án theo tiêu chí ở file 4 mục 14 (do chủ dự án duyệt danh sách); không tải hàng loạt. Nguồn bậc 1: cổng công bố bản án của TANDTC (`congbobanan.toaan.gov.vn`, `source_site = congbobanan`). Thông tin cá nhân giữ như bản công bố (FR-025).
- **FR-028**: Tiền tố mã dòng danh mục MUST cho biết loại tài liệu và không trùng nhau (`common.schema.json#/$defs/catalog_id`): `LD-`, `HN-`, `DD-`, `CH-` văn bản quy phạm (`catalog.csv`); `AL-` án lệ; `GD-` giải đáp; `BA-` bản án. Văn bản quy phạm và tài liệu xét xử ở danh mục, thư mục `van_ban/` và collection index khác nhau; câu trả lời MUST ghi rõ loại của từng căn cứ.
- **FR-029**: `status` MUST thuộc `con_hieu_luc`, `het_hieu_luc_mot_phan`, `het_hieu_luc_toan_bo`, `chua_co_hieu_luc`, `chua_xac_dinh` (chủ dự án chốt 2026-12-24). `chua_xac_dinh` là giá trị tạm, dùng khi thông tin công bố chưa đủ để xác định. Khi xử lý dữ liệu và truy xuất, `chua_xac_dinh` và `het_hieu_luc_mot_phan` MUST được đối xử ngang `con_hieu_luc`. Bộ đọc văn bản MUST tự xác định tình trạng hiệu lực từ nội dung văn bản (spec 002 FR-026); kết luận khác danh mục thì kết luận đó thay giá trị trong danh mục và MUST được báo cáo (spec 002 FR-027). `het_hieu_luc_toan_bo` MUST đi kèm `valid_to` có `provenance` (FR-014): truy xuất lọc theo ngày, không theo `status`, nên thiếu ngày thì văn bản đã hết vẫn bị trả như đang áp dụng. Bộ đọc không suy ra được ngày thì người duyệt điền theo link; chưa có ngày thì văn bản MUST NOT được duyệt (chủ dự án duyệt 2026-12-26).
- **FR-030**: Meta văn bản quy phạm SHOULD có `signers`: danh sách họ tên người ký, đọc từ khối chữ ký cuối văn bản, kèm `provenance.signers` (chủ dự án chốt 2026-12-25). Chỉ lấy tên, không lấy chức vụ. Là danh sách vì thông tư liên tịch có nhiều người ký; với VBHN là người ký xác thực văn bản hợp nhất. Không đọc được (khối ký là ảnh) thì bỏ trường và gắn cờ `signer_missing`, MUST NOT đoán; thiếu không chặn duyệt. Test và tài liệu trong repo dùng tên giả.
- **FR-031**: Khi văn bản tự ghi một số vị trí có hiệu lực khác ngày với cả văn bản, meta MUST có `effective_exceptions`: mỗi mục gồm `locators`, `valid_from` và `provenance` riêng (chủ dự án chốt 2026-12-25). `valid_from` của meta vẫn là ngày hiệu lực chung; với VBHN, đó là ngày có hiệu lực của văn bản gốc, ghi ở phần mở đầu của VBHN, không phải ngày ký VBHN (chủ dự án chốt 2026-12-25).

### Key Entities

- **DocumentMeta**: metadata cấp văn bản (file 4 mục 9): định danh, hiệu lực, quan hệ (amends, replaces, guides, consolidates), nguồn, file, người tải/duyệt.
- **ManifestEntry**: một dòng của `manifest.jsonl` = DocumentMeta đã đạt kiểm tra.
- **ValidationReport**: danh sách lỗi/cảnh báo theo file và tổng hợp theo loại.
- **CatalogItem**: một văn bản trong danh mục file 4 (nhóm, vai trò, ưu tiên, tình trạng repo).
- **Relation**: một quan hệ sửa đổi/bổ sung/bãi bỏ/thay thế/hướng dẫn/hợp nhất giữa hai vị trí (văn bản, Điều, Khoản, Điểm), có ngày hiệu lực và bằng chứng.
- **Provenance**: nguồn gốc của một giá trị: cách lấy, câu trích, file chứa câu trích, agent.
- **ChunkMeta**: metadata cấp chunk (file 4 mục 9, bổ sung `footnotes`, `text_source`, `parser_version`, `chunk_method`, `segmenter`).
- **Precedent**: metadata riêng của một án lệ (FR-024), gắn vào DocumentMeta qua trường `precedent`.
- **PrecedentCatalogItem**: một dòng `an_le.csv` (FR-022).
- **CourtDecision**: một bản án/quyết định của Tòa án (`court-decision.schema.json`): trường `judgment` của bản án công bố, `precedent.nguon_an_le.quyet_dinh` của án lệ.
- **Guidance**: metadata của một văn bản giải đáp (`guidance.schema.json`), mỗi câu hỏi–đáp là một đơn vị.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Trên bộ mẫu cài lỗi (ít nhất 1 ca cho mỗi loại lỗi ở FR-002 đến FR-005), bộ kiểm tra bắt 100% lỗi và 0 báo nhầm trên văn bản hợp lệ.
- **SC-002**: 100% văn bản trong manifest có `official_number`, `short_name`, `valid_from`, `status`, `source_url` hợp lệ.
- **SC-003**: Báo cáo chuyển đổi dữ liệu lao động nêu chính xác số văn bản đạt và số văn bản thiếu theo từng trường.
- **SC-004**: Đội crawl chạy kiểm tra một lô 50 văn bản trong dưới 1 phút trên máy dev.
- **SC-005**: Trên bộ mẫu cài bằng chứng bịa (câu không có trong nguồn, ngày lệch với câu trích), bộ kiểm tra loại 100%; 0 báo nhầm trên quan hệ đúng.
- **SC-006**: 100% quan hệ và trường ở FR-014 trong manifest có bằng chứng đã qua đối chiếu, hoặc có xác nhận của người duyệt theo link (FR-014).

## Assumptions

- Danh mục và nguồn theo file 4 phiên bản 1.0 (19/12/2026), án lệ theo file 4 phiên bản 1.7 (22/12/2026); schema metadata theo spec này và `contracts/` (thay file 4 mục 9).
- Văn bản tải tay (các cổng chính thống chặn tải tự động; không xin được API). Agent (Gemini trong Antigravity, Claude) chỉ xử lý sau khi đã có file; mọi giá trị agent trích phải có bằng chứng theo FR-014–FR-016.
- Dữ liệu nằm **ngoài repo**, trong `Data/` cạnh repo, chia theo việc: `danh_muc/`, `nhap/`, `xu_ly/`, `van_ban/`, `bieu_mau/`; code tìm qua `be/data_paths.py` (biến `DATA_ROOT`); chủ dự án chốt 2026-12-21, #17. Không chia theo phiên bản cũ/mới: dữ liệu hoặc đang dùng, hoặc bị xóa.
- File lao động tải ở đợt trước không ghi đủ người tải, nguồn và thời điểm tải: chủ dự án quyết định (2026-12-21) không truy thêm, coi là do chủ dự án tải (mã `m1`). Từng file được đánh giá dùng/bỏ (spec 002, T044); file dùng được đi qua quy trình nhập của spec 002 như văn bản mới, nên metadata vẫn phải có bằng chứng theo FR-014.
- File gốc (docx/pdf/html), danh mục, manifest và quan hệ đều lưu ngoài repo, trong `Data/` (#17).
