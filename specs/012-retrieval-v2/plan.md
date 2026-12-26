# Implementation Plan: Lập chỉ mục và truy xuất v2

**Branch**: `ide/012-retrieval-v2` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

## Summary

Tách từ plan của spec 002 (phần index của G4, và G5). Đưa file chunk vào collection mới `legal_chunks_v2` kèm hiệu lực và định danh; thêm tham số `as_of`, chọn VBHN, lọc lĩnh vực
mềm vào `Retriever`; lấy checklist theo loại hợp đồng; trả án lệ theo gói. Mọi hành vi mới nằm sau công tắc môi trường, mặc định tắt.

Lý do và phương án đã xét: [research.md](./research.md). Thực thể: [data-model.md](./data-model.md).

## Technical Context

**Language/Version**: Python 3.12–3.14 (spec 002 research R16)

**Primary Dependencies**: `qdrant-client`, `FlagEmbedding` (BGE-M3); không thêm phụ thuộc mới

**Storage**: Qdrant: `legal_chunks_v2`, `precedent_chunks_v2`, `guidance_chunks_v2` (đợt sau), `legal_chunks_v2_hybrid` (chỉ để đo ở T036)

**Testing**: `unittest` với client giả trong CI `backend-tests`; số đo trên VM theo [quickstart.md](./quickstart.md)

**Target Platform**: VM GPU GCP; test offline trên máy dev và CI

**Performance Goals**: lập chỉ mục không chậm hơn v1 quá 20%

**Constraints**: không sửa collection `legal_chunks` (FR-009); tắt công tắc thì chạy như v1; mỗi file code dưới 300 dòng (AGENTS.md)

## Constitution Check

| Nguyên tắc | Kết luận | Căn cứ trong plan |
|---|---|---|
| I. Mọi khẳng định có căn cứ | Đạt | Payload mang `official_number`, `article_title`, `source_url` để code dựng trích dẫn |
| II. LLM trích, code tính | Đạt | Lọc hiệu lực, chọn VBHN, cộng điểm lĩnh vực, checklist đều bằng code |
| III. Đúng thời điểm | Đạt một phần | Lọc `as_of` trong Qdrant, quy định sắp hiệu lực là nhóm riêng có nhãn (R13). Lấy `as_of` từ câu hỏi chưa chốt (#97) |
| IV. Không sửa nguyên văn | Đạt | Tiêu đề chỉ ghép khi dựng chữ cho embedding và LLM (spec 002 FR-005) |
| V. Hợp đồng dữ liệu, fail-closed | Đạt | Đầu vào sai schema hoặc lạ `doc_id` thì dừng trước khi ghi (FR-036) |
| VI. Riêng tư | Đạt | Index chỉ có văn bản công khai |
| VII. Đo trước | Đạt | SC-003, SC-004, SC-008; bật mặc định sau khi đo |
| VIII. Sửa, không đập; đơn giản trước | Đạt | Sửa `retriever.py`, `indexer.py`, `qdrant_store.py` sẵn có; collection cũ giữ làm baseline |

## Project Structure

```text
be/
├── ingestion/indexer.py              # sửa: nhận chunk v2, payload v2, FR-036
├── retrieval/
│   ├── qdrant_store.py               # sửa: payload keys v2, tạo payload index
│   ├── retriever.py                  # sửa: as_of, AS_OF_FILTER, ưu tiên VBHN, lọc lĩnh vực mềm (R13, R14, R22)
│   ├── contract_requirements.py      # mới: checklist theo loại hợp đồng
│   └── precedents.py                 # mới: PrecedentBundle
├── router/semantic_router.py         # sửa: tên lĩnh vực theo spec 001
├── rag/prompt.py, rag/reflection.py  # sửa: dòng tên Điều; lọc mềm
└── eval/run_retrieval.py, golden_stale.json
```

`retriever.py` dưới 300 dòng: phần chọn VBHN và lọc mềm tách module riêng khi file vượt mức.

## Thứ tự làm và điều kiện qua

| Giai đoạn | Nội dung | Qua khi |
|---|---|---|
| G1 | Payload, index, `as_of`, dòng tên Điều (US1, US2) | SC-003 trên VM → PR |
| G2 | Ưu tiên VBHN, lọc lĩnh vực mềm; so dense với dense + sparse (US3) | SC-004 → PR; chủ dự án quyết bật `AS_OF_FILTER` mặc định |
| G3 | Checklist theo loại hợp đồng (US4) | Test xanh → PR; phục vụ spec 007, 011 |
| G4 | Án lệ theo gói (US5) | SC-008 → PR |

## Phụ thuộc

- Spec 002: T025, T038, T049 và dữ liệu đã duyệt (T024). VM GCP: #35.
- #97, #95 chưa quyết; không chặn G1, nhưng cần xong trước khi bật mặc định cho người dùng.

## Complexity Tracking

Không có vi phạm.
