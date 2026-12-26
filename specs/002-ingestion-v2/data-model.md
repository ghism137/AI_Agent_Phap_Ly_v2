# Data model: 002-ingestion-v2

Schema cấp văn bản, quan hệ, chunk: `specs/001-data-contract/contracts/` (không chép lại ở đây). File này mô tả các thực
thể mới của quy trình B1–B5 và cách ingestion v2 dựng chunk. Schema máy kiểm: `contracts/` của spec này.

## 1. Thư mục

```text
Data/                         # ngoài repo, cạnh repo; be/data_paths.py (research R10)
├── danh_muc/catalog.csv, an_le.csv, giai_dap.csv, ban_an.csv, members.csv   # người ghi (spec 001 FR-009, FR-019, FR-022, FR-026–FR-028)
├── nhap/{quy_pham/{LD,HN,DD,CH},an_le,giai_dap,ban_an}/  # người tải thả file {id}.*; không ai sửa; id = LD-01…, AL-04-2016, GD-196-2023, BA-HN3-01
├── xu_ly/{id}/                           # file trung gian B1–B4, bản chép đã đặt tên
├── van_ban/                              # chỉ B5 ghi: văn bản đã duyệt
│   ├── manifest.jsonl, relations.jsonl
│   ├── contract_requirements.json        # chủ dự án duyệt (User Story 4)
│   ├── {domain}/{doc_type}/{doc_id}__{ten_ngan}.{docx|pdf}, …__nguon[-n].html (nếu có), ….meta.json
│   ├── an_le/, giai_dap/, ban_an/{doc_id}__{ten_ngan}.docx, …   # tài liệu xét xử, không chia theo lĩnh vực (lĩnh vực ở linh_vuc)
└── bieu_mau/                             # biểu mẫu (Part I), ngoài spec này
```

Không file nào trong cây này được commit vào repo (#17, research R10).

## 2. WorkItem: một văn bản trong `xu_ly/{id}/`

| File | Bước ghi | Nội dung | Schema |
|---|---|---|---|
| `intake.json` | B1 | Dòng danh mục, file nhận, `file_sha256`, `doc_id`, `doc_type` suy ra, `text_source`, bản lưu trang nguồn (nếu có), `retrieved_at`, `saved_from_url`, cờ dừng | `contracts/intake.schema.json` |
| `text.md` | B2 | Toàn văn bản chữ (NFC); bảng Markdown; dấu chú thích `[^n]` | — (văn bản) |
| `structure.json` | B2 | Cây cấu trúc, chú thích, các trường B2 trích (`method = file_text`), lỗi cấu trúc | `contracts/structure.schema.json` |
| `proposed.meta.json` | B3 (agent) | Đề xuất trường còn thiếu, `not_found`, `conflicts` | `contracts/proposed-meta.schema.json` |
| `proposed.relations.jsonl` | B3 (agent) | Quan hệ đề xuất, chưa có `relation_id` | `contracts/proposed-relation.schema.json` |
| `report.json`, `report.md` | B4 | Kết quả kiểm, hàng đợi duyệt | `contracts/report.schema.json` |
| `review.json` | Người (B5) | Quyết định cho từng mục bị gắn cờ | `contracts/review.schema.json` |

### Trạng thái

```text
inbox ──B1──▶ received ──B2──▶ structured ──B3──▶ proposed ──B4──▶ checked ──B5──▶ approved
   │             │                │                               │
   └─ stopped(B1: thiếu file, thiếu source_url, cần OCR, không xác định doc_type, trùng)
                 └─ stopped(B2: không có Điều nào; án lệ, giải đáp thiếu mục bắt buộc)
                                                                  └─ needs_review (còn cờ) ──người──▶ checked
```

- Trạng thái không lưu riêng: suy từ file đang có trong `xu_ly/{id}/` và cờ `stopped` trong file của bước đó
  (`python -m intake status` in bảng). Một nơi ghi, không lệch.
- Lỗi cấu trúc (FR-008), ảnh trong Điều hoặc phụ lục (FR-033), chữ lạ trước tên phụ lục (FR-034) không làm dừng ở B2: ghi vào `errors` của
  `structure.json`, B4 chặn duyệt bằng mã `structure_error` (§4). `issues` là các chỗ bất thường không chặn.
- `approved` ↔ dòng danh mục `download_status = da_duyet` (B5 đổi).
- Đầu vào của một bước đổi (`inputs_sha256` khác) → kết quả các bước sau bị coi là cũ; `status` báo "cần chạy lại".

## 3. Trường B2 trích bằng code (`method = file_text`)

| Trường | Cách trích | Câu trích |
|---|---|---|
| `official_number` | Dòng `Số: …` ở đầu văn bản (Luật/Bộ luật: dòng `Luật số: …`) | Cả dòng đó |
| `issued_date` | Dòng `…, ngày D tháng M năm YYYY` ở đầu văn bản | Cả dòng đó |
| `issuer` | Khối tên cơ quan góc trên trái (trước quốc hiệu) | Khối đó |

| `signers` | Họ tên trong khối chữ ký (sau `TM.`, `KT.`, chức vụ), trước phụ lục | Khối đó |

Không trích được: để trống, B3 đề xuất. B2 không đoán.

**Phần cuối văn bản (FR-029).** Khối "Nơi nhận" và khối chữ ký vào `excluded_ranges`, lý do `noi_nhan`, `chu_ky`. Phụ lục sau
chữ ký là nút `plNN`. Điều cuối kết thúc trước hai khối này; "Nơi nhận" hoặc chữ ký nằm trong mẫu của phụ lục thuộc nút phụ lục.

**Dòng tiêu đề Phần, Chương, Mục (FR-029).** Không có nút riêng: ký hiệu và tên ghi vào `part`, `chapter`, `chapter_title`, `section`,
`section_title` của các nút Điều bên dưới; các dòng đó vào `excluded_ranges`, lý do `tieu_de`. Điều đứng trước kết thúc trước dòng tiêu đề.

**Nhãn Điều (`provision_roles`, FR-030).** Xét tên Điều trước, rồi tới câu trong Điều:

| Nhãn | Tên Điều | Câu trong Điều |
|---|---|---|
| `hieu_luc` | "Hiệu lực thi hành", "Điều khoản thi hành" | "… này có hiệu lực (thi hành) từ/kể từ ngày …"; "… hết hiệu lực kể từ ngày … này có hiệu lực" |
| `chuyen_tiep` | "Quy định chuyển tiếp", "Điều khoản chuyển tiếp" | — |
| `trach_nhiem` | "Trách nhiệm thi hành", "Tổ chức thực hiện", "Trách nhiệm hướng dẫn" | "… chịu trách nhiệm thi hành … này" |

Điều nói về hiệu lực của việc khác (ví dụ "Hiệu lực của hợp đồng lao động") không mang nhãn. Phần trích “…” trong văn bản sửa đổi
không được xét. Mẫu câu bổ sung chốt khi chạy trên văn bản thật.

## 4. ReviewQueue: mục trong `report.json`

| Trường | Ý nghĩa |
|---|---|
| `kind` | `field` hoặc `relation` |
| `key` | Tên trường, hoặc `type|source|target` của quan hệ |
| `code` | Mã lý do (bảng dưới) |
| `severity` | `block` (không cho B5 duyệt tới khi xử lý) hoặc `warn` (hiện cho người duyệt, không chặn) |
| `value`, `evidence`, `evidence_file`, `method` | Giá trị và bằng chứng đang xét |
| `detail` | Mô tả ngắn, tiếng Việt |

| `code` | Khi nào | Mức |
|---|---|---|
| `schema` | Meta ghép (B1+B2+B3) hoặc quan hệ không đạt schema spec 001 | block |
| `evidence_not_found` | Câu trích không có trong file nêu (R7) | block, giá trị bị loại |
| `value_mismatch` | Giá trị không đọc ra từ câu trích | block, giá trị bị loại |
| `catalog_mismatch` | Số hiệu trong văn bản khác `official_number` danh mục | block |
| `source_mismatch` | Khi có bản lưu trang nguồn: văn bản hoặc danh mục khác trang nguồn (ngày hiệu lực, URL lưu ≠ `source_url`; tình trạng hiệu lực: xem `status_conflict`) | block |
| `doc_type_mismatch` | `doc_type` B3 khác B1 | warn |
| `agent_value` | Mọi giá trị `method = agent` (spec 001 FR-016) | warn |
| `agent_conflict` | Mục `conflicts` do B3 ghi | warn |
| `missing_required` | Trường bắt buộc vẫn trống sau B1–B3 (gồm `valid_from` văn bản không ghi rõ; `valid_to` khi `status = het_hieu_luc_toan_bo`, spec 001 FR-029; `status` trống trong danh mục thì coi là `chua_xac_dinh`, không chặn): người duyệt điền theo `source_url` | block |
| `status_conflict` | Bộ đọc kết luận `status` khác danh mục (FR-027): lấy kết luận của bộ đọc, ghi cả hai giá trị và câu trích. Căn cứ của bộ đọc trái nhau: không kết luận, giữ danh mục | warn; căn cứ trái nhau: block |
| `status_unconfirmed` | `status` lấy từ danh mục, bộ đọc không kết luận được, giá trị khác `chua_xac_dinh`; hết khi `review.json` có quyết định, B5 ghi `method = human`, `source_url`, `checked_at` và `status_checked_at` = ngày duyệt | block |
| `partial_repeal_without_relation` | `het_hieu_luc_mot_phan` không có quan hệ nhắm vào vị trí cụ thể (spec 001 FR-018) | warn |
| `amendment_without_relation` | VBHN có chú thích ghi một vị trí hoặc cụm từ "được sửa đổi", "được bổ sung", "được thay thế", "được bãi bỏ", "được bỏ" mà chưa có quan hệ nhắm vào vị trí đó (`target_doc_id` là `consolidates` của VBHN; vị trí là đơn vị nhỏ nhất chứa dấu `[^n]`, hoặc đơn vị cha của nó). Chú thích chỉ chép lại căn cứ hoặc điều khoản thi hành thì không tính (FR-016) | block |
| `unknown_target` | Quan hệ nhắm vào `doc_id` không có trong danh mục | warn |
| `duplicate_document` | Có nhiều file cho cùng một `doc_id` mà máy không tự chọn chắc chắn, hoặc văn bản đã duyệt (§12) | warn |
| `signer_missing` | Không đọc được người ký (spec 001 FR-030) | warn |
| `structure_error` | Mỗi mục trong `errors` của `structure.json`; `kind = document`, `key` là `code\|detail` của lỗi. Hết khi `review.json` có `accept` kèm `note` không rỗng cho đúng mục đó; `override`, `drop` không dùng được | block |
| `checklist` | Mục kiểm tra máy làm được trong checklist file 4 mục 10 | theo mục |

## 5. B5: ghi kết quả

`approve` ghép meta = giá trị B1 + B2 + B3 đã qua B4 + sửa của người trong `review.json`, rồi:
1. chạy lại B4 trên kết quả ghép; còn mục `block` thì dừng, không ghi gì;
2. chép file văn bản (và trang nguồn, nếu có) đã đặt tên từ `xu_ly/{id}/` vào `van_ban/{domain}/{doc_type}/`, ghi
   `{file_name}.meta.json` cạnh đó (đạt `document-meta.schema.json`), `verified_by = --by`; mỗi mục `structure_error` được `accept` (FR-008, FR-033, FR-034)
   thành một mục của `accepted_issues`: `code`, `detail` như trong `structure.json`, `reason` là nguyên văn `note`;
3. thay dòng của `doc_id` trong `manifest.jsonl`; thay các dòng quan hệ có `source_doc_id = doc_id` trong
   `relations.jsonl` (quan hệ có `relation_id` = 16 ký tự đầu sha256 của `type|source_doc_id#source_locator|target_doc_id#target_locator`);
4. sinh lại `amends`, `amended_by`, `replaces`, `replaced_by`, `guides` của mọi văn bản bị ảnh hưởng từ `relations.jsonl`
   (spec 001 FR-017);
5. đổi `download_status = da_duyet` trong `catalog.csv` (giữ BOM, thứ tự cột, thứ tự dòng);
6. kết luận lại `status` (research R19) cho văn bản này và mọi văn bản bị quan hệ của nó tác động. Khác giá trị đang có thì
   ghi giá trị mới vào meta, manifest (thành `het_hieu_luc_toan_bo` thì ghi cả `valid_to` và `provenance` của nó), cột `status` của danh mục và thêm dòng vào `xu_ly/bao_cao_hieu_luc.csv` (FR-027). Văn bản bị
   tác động chưa nhập kho thì chỉ đổi danh mục và ghi báo cáo.

Các file JSONL sắp theo khóa (`doc_id`, `relation_id`) để diff gọn và chạy lại ra cùng nội dung.

## 6. Chunk v2

Đạt `specs/001-data-contract/contracts/chunk.schema.json`. Cách dựng:

| Trường | Nguồn |
|---|---|
| `chunk_id` | `{doc_id}#{locator}`, thêm `~{n}` khi một đơn vị bị chia thành nhiều mảnh; locator từ `intake.structure` |
| `content` | Nguyên văn `text.md[char_start:char_end]` (bỏ dấu chú thích), bảng Markdown; không chèn tiêu đề Điều vào mảnh thứ hai trở đi, tiêu đề nằm ở `article_title` |
| `article_title`, `chapter`, `chapter_title`, `section`, `section_title`, `part` | Cây cấu trúc |
| `parent_chunk_id` | Mã đơn vị cha `{doc_id}#{locator cha}`: Điều của Khoản, Khoản của Điểm; `null` với Điều. Điều bị chia thì không có chunk nào mang đúng mã đó, nên trường này dùng để **gom** các chunk cùng cha, không dùng để đọc thẳng một chunk. Lấy cả Điều: lọc `doc_id` và `article`, xếp theo `char_start` (chủ dự án duyệt 2026-12-26) |
| `valid_from`, `valid_to`, `amended_by_ref` | `.meta.json`, rồi `effective_exceptions`, rồi `relations.jsonl` (research R12) |
| `provision_roles` | Nút Điều trong cây cấu trúc (§3) |
| `cross_refs` | `be/intake/cross_refs.py` trên đoạn chữ của chunk (research R21) |
| `domain`, `groups`, `contract_types` | `.meta.json`; `contract_types` thêm từ `contract_requirements.json`: chunk của văn bản gốc hoặc của VBHN hợp nhất nó, ở vị trí giao nhau (research R15) |
| `has_table` | Nội dung có bảng Markdown |
| `content_hash` | sha256 của `content` đã chuẩn hóa (R7) |
| `text_source`, `parser_version` | `intake.json`; hằng số phiên bản của `intake.structure` |
| `chunk_method`, `segmenter` | Cách cắt (`structure`, `recursive`; `semantic` chỉ ở Nhận định của án lệ, §10); `segmenter` = model và tham số khi `semantic`, còn lại `null` |

Luật tách (FR-006, chủ dự án chốt 2026-12-25; số đo ở research R20):
- Đơn vị mặc định là Điều (`chunk_method = structure`). Điều không dài hơn `CHUNK_MAX_CHARS` (mặc định 2000) giữ một chunk.
- Điều dài hơn: **mỗi Khoản một chunk** (`chunk_method = structure`). Khoản ngắn hơn `CHUNK_MIN_CHARS` (mặc định 250) gộp với
  Khoản đứng trước, không được thì Khoản đứng sau. Khoản không dài hơn `CHUNK_MAX_CHARS` không bị cắt.
- Khoản dài hơn `CHUNK_MAX_CHARS`, và Điều dài không có Khoản: mỗi ví dụ ("Ví dụ N:") thành một mảnh, trừ khi Khoản hoặc điểm chỉ có một
  ví dụ và cả hai vừa max (chủ dự án chốt 2026-12-25); phần quy định cắt ở đầu điểm, rồi đoạn, rồi câu; một câu vẫn dài hơn max thì cắt sau dấu `;`
  (`chunk_method = recursive` khi phải cắt tới đoạn, câu). Mảnh ngắn hơn min gộp với mảnh kề khi tổng không quá max.
- **Khối liền** không bị cắt khi không dài hơn `CHUNK_SOLID_MAX_CHARS` (mặc định 3000), dù dài hơn max: một ví dụ; công thức kèm danh sách
  "Trong đó"; bảng kèm dòng tên. Ghi cảnh báo `solid_above_max`.
- Không đạt được cả hai ngưỡng thì **`CHUNK_MAX_CHARS` thắng**: chỉ gộp khi tổng không vượt max; không gộp được
  với cả hai chunk kề thì giữ chunk nhỏ hơn min và ghi cảnh báo `chunk_below_min` vào
  IngestReport. Ví dụ hai Khoản 200 và 1900 ký tự: giữ hai chunk. Ngoài khối liền, chỉ đơn vị không được chia (một hàng của bảng, Nội dung án lệ, một
  câu dài hơn max) mới vượt max, ghi cảnh báo `chunk_above_max`.
- Mảnh của một đơn vị: khi một đơn vị (Điều không có Khoản, Khoản không có điểm, điểm, đoạn, câu hỏi–đáp) phải chia tới câu
  hoặc đoạn, mọi mảnh giữ locator của đơn vị đó và thêm `~{n}` vào `chunk_id`, đếm từ 1 theo thứ tự trong văn bản
  (`…#d12k3pb~1`, `…#d12k3pb~2`). Mảnh không gộp với đơn vị khác; đơn vị chỉ ra một chunk thì không có hậu tố. Trích dẫn,
  quan hệ và `cross_refs` dùng phần trước dấu `~`; `char_start`, `char_end` cho biết đúng đoạn của mảnh. `parent_chunk_id`
  của mảnh như của đơn vị nguyên. Khi ingest lại một văn bản, xóa mọi chunk cũ của `doc_id` trước khi ghi, để không sót
  mảnh của lần chia trước.
- Vị trí trong `effective_exceptions` là **ranh giới bắt buộc** (FR-031), kể cả khi Điều ngắn hơn `CHUNK_MAX_CHARS`: Điều 5 có 4 Khoản,
  riêng Khoản 3 hiệu lực khác ngày thì ra `d5k1-k2`, `d5k3`, `d5k4`. Ranh giới này thắng `CHUNK_MIN_CHARS`. Khoản bị quan hệ đã duyệt nhắm tới (cả Khoản hoặc một điểm của nó)
  cũng là ranh giới bắt buộc, trong văn bản đích và trong VBHN (research R12).
- Chunk gồm nhiều Khoản liền nhau có locator dạng khoảng (`d36k2-k4`); `parent_chunk_id` là mã của Điều.
- Đổi một ngưỡng hoặc `parser_version` thì chia lại cả văn bản. Ranh giới và các ngưỡng lưu trong IngestReport để so giữa các lần chạy.
- **Theo ngữ nghĩa** (chỉ dùng cho Nhận định của án lệ, §10; research R17): embed từng đoạn (BGE-M3), tính độ giống nghĩa giữa hai đoạn kề
  nhau, cắt ở chỗ tụt dưới ngưỡng phân vị (mặc định p90 của độ tụt trong phần đó); chunk ngắn hơn min (mặc định 400) gộp vào chunk kề giống
  hơn khi tổng không quá max. `segmenter` ghi model, ngưỡng, min, max (ví dụ `BAAI/bge-m3|p90|min400|max2000`); đổi `segmenter` thì chia
  lại. Test chạy offline với embedding giả (vector xác định từ nội dung), không cần model thật.
- Bảng không dài hơn mức khối liền không bị cắt. Bảng dài hơn: cắt giữa hai hàng (`chunk_method = recursive`), mỗi mảnh mở đầu bằng
  hàng tiêu đề của bảng, thêm `~{n}`; không bao giờ cắt trong một hàng. Một hàng dài hơn max thì đứng riêng, ghi `chunk_above_max`.
  `char_start`/`char_end` của mảnh chỉ tính các hàng của mảnh đó, không tính hàng tiêu đề lặp lại. Bảng không nhận ra được hàng tiêu đề:
  chia không lặp, ghi cảnh báo `table_header_unknown`. Bảng lấy từ PDF là chữ thô, không có cột: văn bản mang cảnh báo `pdf_table_raw` (research R5).
- Phần mở đầu (`mo-dau`: quốc hiệu, căn cứ ban hành) là nút của cây cấu trúc nhưng không thành chunk. Phụ lục nằm ở file riêng dùng
  `doc_id` của văn bản chính và locator `plNN` (`{doc_id}#pl01`) (chủ dự án chốt 2026-12-25). Chữ đứng trước tên phụ lục trong file đó là `mo-dau`,
  kiểm theo FR-034.
- Phụ lục (`plNN`): không quá max thì một chunk; dài hơn thì cắt ở đề mục (`I.`, `II.`, `Mẫu số N`), rồi mục đánh số (`7. …`), rồi đoạn,
  bảng, hàng của bảng (`pl01~1`, `pl01~2`; `chunk_method = recursive` khi phải cắt tới đoạn hoặc hàng). Dòng tên ngắn ngay trên một
  danh sách gạch đầu dòng đi cùng danh sách đó. "Điều 1." trong mẫu của phụ lục không tạo nút Điều. Tên phụ lục ghi vào `appendix_title` và được ghép vào chữ cho
  embedding, LLM như tiêu đề Điều.
- Chunk chỉ có dòng tiêu đề (Điều chỉ có tên, hoặc phần dẫn trước các khoản) gộp vào chunk con đầu tiên (FR-005). Tên hoặc câu dẫn ngắn
  hơn min cộng với Khoản vừa max mà vượt max: giữ chung một chunk, ghi `chunk_above_max`, không cắt Khoản. Phần dẫn từ min trở lên thì
  thành mảnh riêng của Điều (`d1~1`).
- Văn bản sửa đổi: Khoản dài hơn max được cắt trong phần trích “…” ở đầu Điều, rồi Khoản, rồi điểm được trích; mốc đầu tiên của mỗi mức
  đi cùng câu dẫn. Mảnh mang locator của Khoản sửa đổi kèm `~{n}`, không tạo nút hay locator cho đơn vị được trích.
- Văn bản dựng cho embedding và cho LLM = `{short_name} ({official_number})` + dòng `Chương …`, `Mục …` nếu có +
  `Điều N. {article_title}` + nội dung (FR-005; User Story 2). Phần này dựng lúc index, không lưu vào `content`. `content` đã mở đầu bằng dòng
  `Điều N. {article_title}` (chunk cả Điều, chunk đầu của Điều dài) thì không ghép dòng đó lần nữa.
- Trùng `content_hash` trong cùng collection: chỉ bỏ một chunk khi thời gian hiệu lực của nó nằm trọn trong thời gian hiệu lực của chunk kia; khác thời gian thì giữ cả hai (§12). Chunk được giữ nhận thêm `contract_types` của chunk bị bỏ. Ghi vào IngestReport (FR-007).

## 7. Payload Qdrant (`legal_chunks_v2`)

`chunk_id`, `doc_id`, `content`, `official_number`, `short_name`, `official_title`, `doc_type`, `issuer`, `article`,
`article_title`, `clause`, `point`, `chapter`, `chapter_title`, `issued_date`, `valid_from`, `valid_to`, `status`, `domain`, `groups`,
`contract_types`, `source_url`, `consolidates`, `parent_chunk_id`, `char_start` (xếp các chunk của một Điều), `has_table`, `content_hash`, `chunk_method`,
`provision_roles`, `appendix_title`, `cross_refs`, `amended_by_ref` (để câu trả lời nêu được văn bản sửa đổi, tra `relations.jsonl` theo `relation_id`).
Payload index: `valid_from`, `valid_to` (datetime); `domain`, `doc_type`, `groups`, `contract_types`, `doc_id` (keyword).

## 8. ContractRequirement

`Data/van_ban/contract_requirements.json`: mảng `{contract_type, doc_id, locator, loai, muc_do, evidence, verified_by, note}`; `contract_type` theo danh sách
trong file 4 mục 9 (`contract_types`); `doc_id` là văn bản gốc, không ghi VBHN (research R15). Schema: `contracts/contract-requirements.schema.json`. Chủ dự án duyệt nội dung.

| Trường | Giá trị |
|---|---|
| `loai` | `noi_dung`: hợp đồng ghi gì; `hinh_thuc`: văn bản, công chứng, chứng thực, đăng ký; `dieu_kien`: điều kiện của các bên hoặc của tài sản |
| `muc_do` | `bat_buoc`: luật ghi phải có, phải làm; `nen_co`: luật ghi "có thể có" hoặc chỉ gợi ý; `cam`: luật cấm, hoặc đặt giới hạn không được vượt |
| `evidence` | Câu trích nguyên văn cho thấy mức độ; phải có trong văn bản ở `locator` hoặc ở đơn vị cha của nó, vì chữ "phải" thường nằm ở câu dẫn của Điều |
| `verified_by` | Người duyệt; trống thì là bản nháp, không được nạp |

Thẻ `contract_types` trên chunk chỉ dùng để tìm; `loai` và `muc_do` đọc từ file này, vì một Điều có thể có mức khác nhau ở hai loại hợp đồng.

## 9. IngestReport

`be/ingestion_v2_report.json` sau mỗi lần ingest: số văn bản đọc/bị chặn (kèm lý do), số chunk theo cấp
(Điều/Khoản/Điểm/phụ lục), số chunk gộp tiêu đề, số trùng bị bỏ, số chunk có bảng, số chunk thiếu `article_title`, cảnh báo
`chunk_below_min`, `chunk_above_max`, `table_header_unknown`, `image_not_read`, `appendix_preface`, `appendix_blocked`, `accepted_issue_unused` (mục của
`accepted_issues` không còn khớp lỗi nào, thường do đổi `parser_version`), `amender_not_ingested` và `current_text_missing` (chỗ kho thiếu căn cứ, FR-035), danh
sách dòng danh mục `Sửa đổi` không ghi văn bản bị sửa, checksum collection. Dùng để đo SC-001, SC-002.

## 10. Án lệ và bản án (User Story 5, FR-019 đến FR-022, FR-024)

Án lệ không phải văn bản quy phạm (spec 001 FR-022). Án lệ = phần giới thiệu do TANDTC viết + một bản án/quyết định gốc.
Bộ tách có hai lớp: **lớp bản án** (đầu bản án, Nội dung vụ án, Nhận định, Quyết định; locator `ba-…` khi tách bản án công
bố, `al-…` khi nằm trong án lệ) dùng chung cho bản án công bố (spec 001 FR-027) và **lớp giới thiệu** riêng của án lệ.
Cấu trúc (theo Án lệ 04/2016/AL, khoảng 18.000 ký tự):

| Mục | Nhận biết | Locator | Vai trò chunk (`part_role`) | Cách chia |
|---|---|---|---|---|
| Đầu: số án lệ, ngày thông qua, quyết định công bố | Dòng "Án lệ số NN/YYYY/AL", dòng "Được Hội đồng Thẩm phán … thông qua …" | (vào meta) | — | Trích vào `precedent` |
| Nguồn án lệ | Tiêu đề "Nguồn án lệ:" | `al-nguon` | `the` | Cấu trúc: cả phần giới thiệu thành **một chunk thẻ** `al-the`; chia đệ quy chỉ khi vượt ngưỡng |
| Vị trí nội dung án lệ (án lệ đời sau) | "Vị trí nội dung án lệ:" | `al-vi-tri` | `the` | như trên |
| Khái quát nội dung | "Khái quát nội dung của án lệ:" (có thể gồm Tình huống án lệ, Giải pháp pháp lý) | `al-khai-quat` | `the` | như trên |
| Quy định pháp luật liên quan | "Quy định của pháp luật liên quan đến án lệ:" | `al-quy-dinh` | `the` | như trên; từng dòng nối sang `doc_id`/locator (FR-022) |
| Từ khóa | "Từ khóa của án lệ:" | `al-tu-khoa` | `the` | như trên |
| Nội dung vụ án | "NỘI DUNG VỤ ÁN" | `al-vu-an-d{n}` | `vu_an` | Cấu trúc theo mốc trình bày (nguyên đơn, bị đơn, người có quyền lợi liên quan, bản án sơ thẩm, phúc thẩm, kháng nghị), rồi chia đệ quy theo đoạn, câu (`recursive`) |
| Nhận định | "NHẬN ĐỊNH CỦA TÒA ÁN" hoặc câu "… nhận định:" | `al-nhan-dinh-d{n}` | `nhan_dinh` | Theo ngữ nghĩa trên đơn vị đoạn (thuật toán §6); đoạn có `is_precedent_holding` luôn là ranh giới; câu mở "Về …" là gợi ý ranh giới |
| Quyết định | "QUYẾT ĐỊNH"; câu "Bởi các lẽ trên, căn cứ …" thuộc mục này | `al-quyet-dinh` | `quyet_dinh` | Một chunk; vượt ngưỡng thì tách theo mục 1., 2. |
| Nội dung án lệ | "NỘI DUNG ÁN LỆ" | `al-noi-dung` | `noi_dung` | Một chunk, không chia, nguyên văn |

- Đoạn: án lệ có số đoạn `[n]` thì dùng số đó (`numbered = true`); không có thì tự đếm theo thứ tự đoạn trong mục.
- Đoạn nhận định trùng (sau chuẩn hóa NFC, gộp khoảng trắng, bỏ ngoặc kép) với một đoạn của Nội dung án lệ: `is_precedent_holding = true`.
- Mảnh của một đoạn dài, hoặc của thẻ `al-the` khi vượt ngưỡng, thêm `~{n}` như §6 (`al-vu-an-d3~1`, `al-the~2`); bản án công bố cũng vậy (`ba-nhan-dinh-d5~1`).
- Mục "Vị trí nội dung án lệ" không bắt buộc (án lệ đời đầu không có): thiếu thì bỏ qua, không dừng. Tám mục còn lại bắt buộc.
- Thiếu một mục bắt buộc, hoặc không tìm được ranh giới Nhận định/Quyết định: dừng ở B2 (`stopped`), không đoán.
- Chunk mang tiền tố khi dựng văn bản cho embedding và LLM: `Án lệ số {so_an_le} – {tên mục}` (không lưu vào `content`).
- Index: collection riêng `precedent_chunks_v2`, payload như §7 cộng `part_role`, `is_precedent_holding`, `loai_an`,
  `linh_vuc`, `so_an_le`, `tu_khoa`. Truy xuất trả `PrecedentBundle` (thẻ, Nội dung án lệ, Nhận định, Quyết định; Nội dung vụ
  án khi bước gọi yêu cầu) theo `doc_id` của chunk khớp.
- Tên đương sự giữ như bản công bố (spec 001 FR-025); test dùng án lệ tổng hợp tên giả, bản thật chỉ chạy ngoài repo.
- Bản án công bố: chỉ lớp bản án; thêm mục `ba-dau` (tòa, số, ngày, thành phần, đương sự) vào meta `judgment`, không thành
  chunk; không có thẻ và Nội dung án lệ; collection `precedent_chunks_v2` dùng chung với án lệ, phân biệt bằng `doc_type`;
  khi xếp hạng, bản án đứng sau án lệ (trọng số do eval chọn).

## 11. Giải đáp vướng mắc (FR-023)

Văn bản giải đáp của TANDTC (spec 001 FR-026) gồm: phần đầu (cơ quan, số, ngày, nơi nhận); các **phần** theo loại án
(ví dụ "I. HÌNH SỰ", "II. DÂN SỰ"); trong mỗi phần là các **câu hỏi đánh số**, mỗi câu gồm câu hỏi và câu trả lời (thường có
viện dẫn điều luật); phần cuối (nơi nhận, chữ ký). Dấu hiệu cụ thể chốt trên file thật khi làm T052.

| Nút | Level | Locator | Chunk |
|---|---|---|---|
| Phần đầu | `muc` | `gd-dau` | Không (vào meta) |
| Phần theo loại án | `muc` | `gd-p{n}` | Không; ghi `guidance.phan[].loai`, phần hình sự, hành chính `nhan = false`, không index |
| Câu hỏi–đáp | `cau-hoi` | `gd-p{n}-c{m}` | Một chunk (`part_role = hoi_dap`, `chunk_method = structure`); chia đệ quy theo đoạn chỉ khi vượt ngưỡng, câu hỏi lặp lại ở đầu mỗi mảnh, `chunk_id` thêm `~{n}` như §6 (`gd-p2-c3~1`) |

- PDF scan: B1 dừng với cờ `ocr`; bản chữ OCR để ở `xu_ly/{id}/`, giữ ngắt trang để người duyệt đối chiếu từng từ với bản scan;
  chỉ sang B2 khi đã xác nhận đối chiếu. `text_source = ocr` giữ nguyên sau khi duyệt.
- Viện dẫn trong câu trả lời ghi vào `cross_refs` của chunk và nối sang `doc_id`/locator như FR-022; B4 gắn cờ khi điều luật
  được viện dẫn đã hết hiệu lực tại ngày nhập (giải đáp có thể đã lỗi thời).
- Văn bản sau ghi thay thế/sửa một câu giải đáp trước: quan hệ `replaces` ở `relations.jsonl` với locator `gd-…`.
- Index: collection `guidance_chunks_v2`, payload như §7 cộng `part_role`, `linh_vuc`, loại phần.

## 12. Xử lý trùng theo trạng thái (FR-007)

Tải thừa là bình thường (dòng "Tải một phần" nhưng tải cả, hoặc tải thêm VBHN). Quy trình không xóa file trong `nhap/`; file
không dùng được ghi trong `intake.json` (`received[].role = ignored`, kèm `duplicate_of` nếu trùng nội dung).

| Trường hợp | Nhận biết | Xử lý |
|---|---|---|
| Cùng một file | Cùng `file_sha256` | Giữ file nhận trước; file sau ghi `duplicate_of`, không xử lý (R9) |
| Cùng văn bản, khác file | Cùng `doc_id` (cùng số hiệu) | Văn bản đã `da_duyet`: giữ bản đã duyệt, file mới vào hàng đợi mã `duplicate_document` (`warn`), người duyệt quyết có thay không. Chưa duyệt: chọn theo dạng file (FR-025): docx `chu` → pdf `chu` → `lan_lon` → `scan`, `scan_co_chu`; `loi_font`, `hong` không được chọn. Ngang nhau thì dùng file đầu theo tên và gắn `duplicate_document` |
| Văn bản gốc và VBHN | `consolidates` của VBHN là `doc_id` văn bản gốc; hai số hiệu khác nhau | Không phải trùng: giữ cả hai, mỗi văn bản một dòng danh mục (VBHN thêm chữ vào mã: `LD-15` và `LD-15b`). Khi truy xuất: lọc theo hiệu lực tại `as_of` trước, còn cả hai ở vị trí giao nhau thì lấy VBHN (R14) |
| Văn bản sửa đổi và VBHN đã gộp nó | `consolidated_through` của VBHN có văn bản sửa đổi | Không phải trùng: giữ cả hai. Khi truy xuất, chunk VBHN đã có trong kết quả thì bỏ chunk của văn bản sửa đổi nói về cùng chỗ sửa (R14) |
| Nhiều VBHN của cùng văn bản gốc | Cùng `consolidates` | Giữ tất cả. Trong từng nhóm `dang_hieu_luc`, `sap_hieu_luc` (FR-004), ở vị trí giao nhau (R14) lấy VBHN có `issued_date` mới nhất. VBHN mới gộp phần sửa đổi chưa có hiệu lực thì chỉ các Khoản bị sửa mang nhãn `sap_hieu_luc` (R12); chữ đang áp dụng lấy từ VBHN trước hoặc văn bản gốc. Không so ngày ban hành của VBHN với `as_of` (chủ dự án chốt 2026-12-25, #93) |
| Cùng đoạn chữ ở hai văn bản | Cùng `content_hash` | Thời gian hiệu lực của chunk này nằm trọn trong của chunk kia: bỏ chunk nằm trong (bằng nhau thì bỏ chunk của văn bản có `issued_date` cũ hơn); chunk được giữ nhận thêm `contract_types` của chunk bị bỏ. Khác thời gian: giữ cả hai, vì bỏ bản cũ thì câu hỏi về thời điểm trước đó mất căn cứ; bộ lọc `as_of` chọn đúng bản |

File nộp vào mã của văn bản khác (VBHN đặt tên bằng mã của văn bản gốc) có số hiệu lệch danh mục: B4 gắn `catalog_mismatch`,
người điều phối thêm dòng danh mục cho VBHN rồi đổi tên file.
