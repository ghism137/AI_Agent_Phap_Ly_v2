# Data model: 002-ingestion-v2

Schema cấp văn bản, quan hệ, chunk: `specs/001-data-contract/contracts/` (không chép lại ở đây). File này mô tả các thực
thể mới của quy trình B1–B5 và cách ingestion v2 dựng chunk. Schema máy kiểm: `contracts/` của spec này.

## 1. Thư mục

```text
Data/                         # ngoài repo, cạnh repo; be/data_paths.py (research R10)
├── danh_muc/catalog.csv, members.csv     # người ghi (spec 001 FR-009, FR-019)
├── nhap/{id}/                            # người tải thả file; không ai sửa
├── xu_ly/{id}/                           # file trung gian B1–B4, bản chép đã đặt tên
├── van_ban/                              # chỉ B5 ghi: văn bản đã duyệt
│   ├── manifest.jsonl, relations.jsonl
│   ├── contract_requirements.json        # chủ dự án duyệt (User Story 4)
│   └── {domain}/{doc_type}/{doc_id}__{ten_ngan}.{docx|pdf}, …__nguon[-n].html, ….meta.json
└── bieu_mau/                             # biểu mẫu (Part I), ngoài spec này
```

Không file nào trong cây này được commit vào repo (#17, research R10).

## 2. WorkItem: một văn bản trong `xu_ly/{id}/`

| File | Bước ghi | Nội dung | Schema |
|---|---|---|---|
| `intake.json` | B1 | Dòng danh mục, file nhận, `file_sha256`, `doc_id`, `doc_type` suy ra, `text_source`, bản lưu trang nguồn, `retrieved_at`, `saved_from_url`, cờ dừng | `contracts/intake.schema.json` |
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
   └─ stopped(B1: thiếu file, thiếu trang nguồn, cần OCR, không xác định doc_type, trùng)
                 └─ stopped(B2: cấu trúc không tăng liên tục, không có Điều nào)
                                                                  └─ needs_review (còn cờ) ──người──▶ checked
```

- Trạng thái không lưu riêng: suy từ file đang có trong `xu_ly/{id}/` và cờ `stopped` trong file của bước đó
  (`python -m intake status` in bảng). Một nơi ghi, không lệch.
- `approved` ↔ dòng danh mục `download_status = da_duyet` (B5 đổi).
- Đầu vào của một bước đổi (`inputs_sha256` khác) → kết quả các bước sau bị coi là cũ; `status` báo "cần chạy lại".

## 3. Trường B2 trích bằng code (`method = file_text`)

| Trường | Cách trích | Câu trích |
|---|---|---|
| `official_number` | Dòng `Số: …` ở đầu văn bản (Luật/Bộ luật: dòng `Luật số: …`) | Cả dòng đó |
| `issued_date` | Dòng `…, ngày D tháng M năm YYYY` ở đầu văn bản | Cả dòng đó |
| `issuer` | Khối tên cơ quan góc trên trái (trước quốc hiệu) | Khối đó |

Không trích được: để trống, B3 đề xuất. B2 không đoán.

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
| `source_mismatch` | Văn bản ↔ trang nguồn khác nhau (ngày hiệu lực, tình trạng, URL lưu ≠ `source_url`) | block |
| `doc_type_mismatch` | `doc_type` B3 khác B1 | warn |
| `agent_value` | Mọi giá trị `method = agent` (spec 001 FR-016) | warn |
| `agent_conflict` | Mục `conflicts` do B3 ghi | warn |
| `missing_required` | Trường bắt buộc vẫn trống sau B1–B3 | block |
| `partial_repeal_without_relation` | `het_hieu_luc_mot_phan` không có quan hệ nhắm vào vị trí cụ thể (spec 001 FR-018) | block |
| `unknown_target` | Quan hệ nhắm vào `doc_id` không có trong danh mục | warn |
| `checklist` | Mục kiểm tra máy làm được trong checklist file 4 mục 10 | theo mục |

## 5. B5: ghi kết quả

`approve` ghép meta = giá trị B1 + B2 + B3 đã qua B4 + sửa của người trong `review.json`, rồi:
1. chạy lại B4 trên kết quả ghép; còn mục `block` thì dừng, không ghi gì;
2. chép file văn bản và trang nguồn đã đặt tên từ `xu_ly/{id}/` vào `van_ban/{domain}/{doc_type}/`, ghi
   `{file_name}.meta.json` cạnh đó (đạt `document-meta.schema.json`), `verified_by = --by`;
3. thay dòng của `doc_id` trong `manifest.jsonl`; thay các dòng quan hệ có `source_doc_id = doc_id` trong
   `relations.jsonl` (quan hệ có `relation_id` = 16 ký tự đầu sha256 của `type|source_doc_id#source_locator|target_doc_id#target_locator`);
4. sinh lại `amends`, `amended_by`, `replaces`, `replaced_by`, `guides` của mọi văn bản bị ảnh hưởng từ `relations.jsonl`
   (spec 001 FR-017);
5. đổi `download_status = da_duyet` trong `catalog.csv` (giữ BOM, thứ tự cột, thứ tự dòng).

Các file JSONL sắp theo khóa (`doc_id`, `relation_id`) để diff gọn và chạy lại ra cùng nội dung.

## 6. Chunk v2

Đạt `specs/001-data-contract/contracts/chunk.schema.json`. Cách dựng:

| Trường | Nguồn |
|---|---|
| `chunk_id` | `{doc_id}#{locator}`; locator từ `structure.py` |
| `content` | Nguyên văn đơn vị (bỏ dấu chú thích), bảng Markdown |
| `article_title`, `chapter`, `chapter_title`, `section`, `section_title`, `part` | Cây cấu trúc |
| `parent_chunk_id` | Chunk Điều chứa Khoản; chunk Khoản chứa Điểm; `null` với Điều |
| `valid_from`, `valid_to`, `amended_by_ref` | `.meta.json` rồi áp `relations.jsonl` (research R12) |
| `domain`, `groups`, `contract_types` | `.meta.json`; `contract_types` thêm từ `contract_requirements.json` theo locator |
| `has_table` | Nội dung có bảng Markdown |
| `content_hash` | sha256 của `content` đã chuẩn hóa (R7) |
| `text_source`, `parser_version` | `intake.json`; hằng số phiên bản của `structure.py` |

Luật tách:
- Đơn vị mặc định là Điều. Điều dài hơn `CHUNK_MAX_CHARS` (mặc định 2000, như v1) tách theo Khoản; Khoản vẫn dài thì
  tách theo Điểm (FR-006). Bảng không bị cắt giữa chừng; bảng quá dài giữ nguyên một chunk, ghi cảnh báo.
- Chunk chỉ có dòng tiêu đề (Điều chỉ có tên, hoặc phần dẫn trước các khoản) gộp vào chunk con đầu tiên (FR-005).
- Văn bản dựng cho embedding và cho LLM = `{short_name} ({official_number})` + dòng `Chương …`, `Mục …` nếu có +
  `Điều N. {article_title}` + nội dung (FR-005; User Story 2). Phần này dựng lúc index, không lưu vào `content`.
- Trùng `content_hash` trong cùng collection: giữ chunk của văn bản có `valid_from` mới nhất, ghi vào IngestReport (FR-007).

## 7. Payload Qdrant (`legal_chunks_v2`)

`chunk_id`, `doc_id`, `content`, `official_number`, `short_name`, `official_title`, `doc_type`, `issuer`, `article`,
`article_title`, `clause`, `point`, `chapter`, `chapter_title`, `valid_from`, `valid_to`, `status`, `domain`, `groups`,
`contract_types`, `source_url`, `consolidates`, `parent_chunk_id`, `has_table`, `content_hash`.
Payload index: `valid_from`, `valid_to` (datetime); `domain`, `doc_type`, `groups`, `contract_types`, `doc_id` (keyword).

## 8. ContractRequirement

`Data/van_ban/contract_requirements.json`: mảng `{contract_type, doc_id, locator, note}`; `contract_type` theo danh sách
trong file 4 mục 9 (`contract_types`). Schema: `contracts/contract-requirements.schema.json`. Chủ dự án duyệt nội dung.

## 9. IngestReport

`be/ingestion_v2_report.json` sau mỗi lần ingest: số văn bản đọc/bị chặn (kèm lý do), số chunk theo cấp
(Điều/Khoản/Điểm/phụ lục), số chunk gộp tiêu đề, số trùng bị bỏ, số chunk có bảng, số chunk thiếu `article_title`, checksum
collection. Dùng để đo SC-001, SC-002.
