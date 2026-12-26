# Implementation Plan: Ingestion v2 — quy trình nhập văn bản tải tay, hiệu lực, chunk có ngữ cảnh

**Branch**: `ide/002-ingestion-v2` | **Date**: 2026-12-21 | **Spec**: [spec.md](./spec.md)

## Summary

Hai phần, làm theo thứ tự:
1. **Nhập dữ liệu (User Story 0)**: gói mới `be/intake/` chạy B1 (nhận file), B2 (trích chữ, tách cấu trúc), B4 (kiểm
   câu trích, đối chiếu văn bản ↔ danh mục, và trang nguồn đã lưu nếu có), B5 (người duyệt ghi `manifest.jsonl`, `relations.jsonl`).
   B3 là skill `intake-b3` cho agent trong IDE. Tất cả offline, không gọi model, xác định, kiểm bằng JSON Schema của
   spec 001 và `contracts/` của spec này.
2. **Ingestion v2 (User Story 1–4)**: chunk theo `chunk.schema.json` từ `manifest.jsonl`, dùng chung bộ tách cấu trúc
   với B2; hiệu lực cấp chunk từ quan hệ đã duyệt; collection mới `legal_chunks_v2`; lọc `as_of` trong Qdrant sau công
   tắc `AS_OF_FILTER`; thẻ `contract_types` từ dữ liệu duyệt tay.

Lý do và phương án đã xét: [research.md](./research.md). Thực thể và luật: [data-model.md](./data-model.md).

## Technical Context

**Language/Version**: Python 3.12–3.14 (code không dùng cú pháp mới hơn 3.12; research R16)

**Primary Dependencies**: thư viện chuẩn (`zipfile`, `xml.etree`, `html.parser`, `csv`, `unicodedata`) cho B1/B2/B4/B5;
thêm `jsonschema` (R8) và `pypdf` (R5); giữ `qdrant-client`, `FlagEmbedding` (BGE-M3) cho ingestion; LibreOffice
`soffice` tùy chọn cho `.doc` (R4)

**Storage**: file trong `Data/` ngoài repo (CSV, JSON, JSONL, docx/pdf/html; `be/data_paths.py`, R10); Qdrant collection
`legal_chunks_v2`

**Testing**: `unittest` trong `be/tests/`, chạy trong CI `backend-tests`; docx mẫu sinh trong test; lô thử 5 văn bản
thật chạy tay theo [quickstart.md](./quickstart.md)

**Target Platform**: máy dev Windows (B1–B5), Ubuntu CI, VM GPU GCP (embedding, Qdrant)

**Project Type**: thư viện + CLI trong backend web hiện có

**Performance Goals**: B1–B4 cho một lô 56 văn bản dưới 2 phút trên máy dev; ingestion không chậm hơn v1 quá 20%

**Constraints**: B1, B2, B4 không mạng, không model, không khóa API (FR-018); fail-closed (constitution V); không sửa
collection `legal_chunks` (FR-009); mỗi file code dưới 300 dòng (AGENTS.md)

**Scale/Scope**: danh mục 273 dòng, trong đó 128 dòng lao động và 61 dòng `chung` cần nhập (đếm 2026-12-26); vài nghìn chunk

## Constitution Check

*Trước Phase 0 và sau Phase 1: đạt.*

| Nguyên tắc | Kết luận | Căn cứ trong plan |
|---|---|---|
| I. Mọi khẳng định có căn cứ | Đạt | Mọi giá trị metadata và quan hệ có câu trích được máy kiểm (R7); chunk mang `official_number`, `article_title`, `source_url` để code dựng trích dẫn |
| II. LLM trích, code tính | Đạt | Ngày, `doc_id`, `relation_id`, hiệu lực cấp chunk, khử trùng đều bằng code; agent B3 chỉ đề xuất kèm câu trích |
| III. Đúng thời điểm | Đạt | `valid_from`/`valid_to` cấp chunk, tới từng Khoản bị sửa (R12); lọc `as_of` trong Qdrant, quy định sắp hiệu lực là nhóm riêng có nhãn (R13); văn bản cũ giữ lại, gắn `valid_to` |
| IV. Không sửa nguyên văn | Đạt | `content` nguyên văn; chú thích tách ra `footnotes`; tiêu đề Điều chỉ thêm khi dựng văn bản cho embedding/LLM |
| V. Hợp đồng dữ liệu, fail-closed | Đạt | Thiếu file/`source_url`, cần OCR, không rõ `doc_type`, cấu trúc lỗi → dừng; B5 chỉ ghi khi không còn mục `block`; không ghi giá trị giả (`valid_to` để null, không `9999-12-31`) |
| VI. Riêng tư | Đạt | Chỉ văn bản luật công khai; B3 chạy trong IDE (Gemini), không gửi tài liệu người dùng; tên người tải/duyệt chỉ nằm trong `Data/`, repo chỉ dùng mã |
| VII. Đo trước | Đạt | Test offline cho từng bước; lô thử 5 văn bản cài sẵn lỗi; SC-001..004 đo bằng IngestReport và eval retrieval |
| VIII. Sửa, không đập; đơn giản trước | Đạt, có ghi chú | Code v1 và `legal_chunks` giữ nguyên; lọc `as_of` sau công tắc tắt mặc định; B5 là CLI, không web; thêm 2 phụ thuộc nhỏ (xem Complexity Tracking) |

Ràng buộc kỹ thuật: dùng Qdrant + BGE-M3 sẵn có; "crawl do người khác làm, ranh giới là chuẩn file 4 và bộ kiểm của spec
001": B4 chính là bộ kiểm đó.

## Project Structure

### Documentation (this feature)

```text
specs/002-ingestion-v2/
├── spec.md
├── plan.md              # file này
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/           # Phase 1: intake, structure, proposed-meta, proposed-relation, report, review,
│                        #          contract-requirements (.schema.json), cli.md
├── checklists/
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
be/
├── intake/                      # mới: B1, B2, B4, B5
│   ├── __main__.py              # CLI (contracts/cli.md)
│   ├── paths.py                 # đường dẫn danh_muc/nhap/xu_ly/van_ban qua be/data_paths.py
│   ├── catalog.py               # đọc/ghi catalog.csv (giữ BOM, thứ tự)
│   ├── ids.py                   # official_number → doc_id, doc_type từ đuôi số hiệu, locator, relation_id
│   ├── schemas.py               # nạp contracts spec 001 + 002 vào registry jsonschema
│   ├── jsonio.py                # ghi xác định (sort_keys, os.replace), inputs_sha256
│   ├── docx_text.py             # WordprocessingML → text.md, bảng Markdown, chú thích
│   ├── pdf_text.py              # pypdf, kiểm lớp chữ
│   ├── html_text.py             # trang nguồn → chữ hiển thị, saved-from URL, nhãn theo source_site
│   ├── structure/               # cây Phần/Chương/Mục/Điều/Khoản/Điểm, kiểm tăng liên tục (dùng chung với ingestion v2)
│   ├── b1_receive.py
│   ├── b2_extract.py
│   ├── evidence.py              # chuẩn hóa, tìm câu trích, đọc ngày/số hiệu từ câu
│   ├── b4_check.py
│   ├── b4_relations.py
│   ├── report_md.py             # report.json → report.md
│   └── b5_approve.py
├── ingestion/
│   ├── (v1 giữ nguyên: loader.py, legal_parser.py, chunker.py, cleaner.py)
│   ├── indexer.py               # sửa: nhận chunk v2, payload v2, payload index
│   ├── v2_manifest.py           # đọc manifest.jsonl, relations.jsonl, contract_requirements.json
│   ├── v2_validity.py           # hiệu lực cấp chunk từ quan hệ (R12)
│   └── v2_chunker.py            # chunk theo chunk.schema.json, gộp tiêu đề, tách điểm, khử trùng, IngestReport
├── retrieval/
│   ├── retriever.py             # sửa: as_of, AS_OF_FILTER, ưu tiên VBHN (R13, R14)
│   └── qdrant_store.py          # sửa: payload keys v2, tạo payload index
└── tests/
    ├── fixtures_docx.py         # sinh docx mẫu trong bộ nhớ
    ├── test_intake_b1.py, test_intake_text.py, test_intake_structure.py,
    ├── test_intake_b4.py, test_intake_b5.py
    └── test_ingestion_v2.py
.gitignore                       # chặn thư mục dữ liệu trong repo (R10)
../Data/                 # ngoài repo: catalog.csv, members.csv, contract_requirements.json (mới), …
```

**Structure Decision**: backend hiện có (`be/`), thêm gói `be/intake/` và các module `v2_*` trong `be/ingestion/`; không
tạo dự án mới. Frontend không đổi trong spec này.

## Thứ tự làm và điều kiện qua

| Giai đoạn | Nội dung | Qua khi |
|---|---|---|
| G1 Nền | `ids.py`, `schemas.py`, `jsonio.py`, `catalog.py`, `evidence.py`, phụ thuộc mới, `.gitignore` | Test đơn vị xanh trên CI |
| G2 B1 + B2 | Nhận file, trích chữ (docx, pdf, html), tách cấu trúc | Test B1/B2 xanh; chạy trên 5 văn bản thật ra `text.md` đọc được |
| G3 B4 + B5 | Kiểm, báo cáo, duyệt | Lô thử 5 văn bản (quickstart mục 4) đạt SC-005, SC-006 → mở PR (User Story 0) |
| G4 Ingestion v2 | Chunk v2, hiệu lực, khử trùng, index `legal_chunks_v2` | SC-001, SC-002 trên dữ liệu đã duyệt → PR |
| G5 Truy xuất | `as_of`, ưu tiên VBHN, `contract_types`, lọc lĩnh vực mềm; so dense với dense + sparse | SC-003, SC-004 trên VM → PR; bật `AS_OF_FILTER` mặc định sau khi qua |

Mỗi giai đoạn một PR theo user story (R-sync trong `.Agent/rules/branching.md`). G4–G5 cần dữ liệu đã duyệt và VM GCP
(#35); G1–G3 không phụ thuộc.

## Ngoài phạm vi, phụ thuộc

- FR-011 (lọc lĩnh vực mềm): đã chốt ở #98, làm ở T061; mức cộng điểm đo khi có dữ liệu hôn nhân gia đình và đất đai.
- OCR PDF scan: spec 009. Văn bản cần OCR dừng ở B1 với cờ `ocr`.
- Nơi lưu dữ liệu (#17): đã chốt ngoài repo (R10).

## Complexity Tracking

| Vi phạm / thêm mới | Vì sao cần | Phương án đơn giản hơn bị loại vì |
|---|---|---|
| Phụ thuộc `jsonschema` | Spec 001 FR-021: schema là nguồn kiểm duy nhất, `$ref` chéo file | Tự viết kiểm tra: chép luật vào code, hai nguồn sự thật |
| Phụ thuộc `pypdf` | Văn bản chỉ có PDF có lớp chữ (spec 001 FR-012) | Bắt người tải chuyển PDF sang docx: sai chữ, mất dấu vết nguồn |
| Gói mới `be/intake/` cạnh `be/ingestion/` | Vòng đời khác (máy dev, có người duyệt) và giữ v1 để so | Sửa thẳng v1: mất baseline, trái edge case "giữ collection cũ" |
