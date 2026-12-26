---
description: "Tasks cho 012-retrieval-v2"
---

# Tasks: Lập chỉ mục và truy xuất v2

**Input**: `specs/012-retrieval-v2/` (plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md); đầu vào dữ liệu từ spec 002

**Tests**: bắt buộc (constitution VII). Mỗi task code viết test của chính nó; test chạy bằng lệnh của CI, không mạng, không Qdrant, không model.

**Số task**: T026–T031, T035, T036, T039, T050, T061 chuyển từ spec 002 ngày 2026-12-26, giữ nguyên số. Task mới đánh tiếp từ T062. "Spec 002 T0xx" là task ở
`specs/002-ingestion-v2/tasks.md`. Cách ghi vai, agent, trạng thái: `.Agent/rules/jobs.md`.

---

## Phase 1: User Story 1 - Không trích dẫn quy định hết hiệu lực (P1)

**Goal**: truy xuất theo `as_of`, trả kèm quy định sắp có hiệu lực và nhãn (FR-004).

**Independent Test**: với `as_of` hôm nay không có chunk của văn bản đã bị thay trong top-k; với `as_of` trước ngày thay thì có (SC-003).

- [ ] T026 [P] [US1] Sửa `be/retrieval/qdrant_store.py`: thêm danh sách payload v2 theo data-model.md §7, tạo payload index (`valid_from`, `valid_to` kiểu datetime; `domain`, `doc_type`, `groups`, `contract_types`, `doc_id` kiểu keyword) khi tạo collection khác `legal_chunks`; collection `legal_chunks` giữ hành vi cũ; test trong `be/tests/test_qdrant_store_v2.py` bằng client giả; payload có `provision_roles` (spec 002 FR-030), `amended_by_ref` (data-model.md §7)
- [ ] T027 [US1] Sửa `be/retrieval/retriever.py`: tham số `as_of` cho `Retriever.search` và `RerankingRetriever.search`, công tắc `AS_OF_FILTER` (mặc định tắt), bộ lọc lồng `DatetimeRange` + `IsNull` theo research R13, CLI `--as-of`; thêm ca vào `be/tests/test_retriever.py` (tắt công tắc thì filter như cũ; bật thì filter đúng cấu trúc); truy vấn thứ hai lấy nhóm `sap_hieu_luc` trong `UPCOMING_MONTHS` tháng kể từ ngày hỏi (mặc định 12), chỉ khi `as_of` không trước ngày hỏi, tối đa `UPCOMING_K`, mỗi kết quả có `hieu_luc` và `valid_from` (FR-004); ngày hỏi truyền vào được để test; trả kèm chunk của quy định sửa đổi cho chunk gốc còn dùng dù đã bị sửa một phần (FR-004, spec 002 research R12); test `as_of` quá khứ, hôm nay, tương lai, và VBHN ban hành sau `as_of`; test: Điều đang áp dụng và bản sửa đổi từ 2027-03-01 cùng được trả, đúng nhãn; `status` `con_hieu_luc`, `het_hieu_luc_mot_phan`, `chua_xac_dinh` cho cùng kết quả và cùng điểm. Chunk `sap_hieu_luc` có cờ `thieu_ban_hien_hanh` khi kho không có chữ đang áp dụng ở vị trí giao nhau (FR-035; tra bằng lọc payload, không qua embedding; hàm so vị trí giao nhau của spec 002 T025); test có cờ, không có cờ, và quan hệ `supplements` không sinh cờ
- [ ] T028 [US1] Thêm `--collection`, `--as-of` và chỉ số stale rate vào `be/eval/run_retrieval.py`; tạo `be/eval/golden_stale.json` (câu hỏi rơi vào văn bản đã bị thay, ví dụ BLLĐ 2012, NĐ 12/2022; mỗi ca có `as_of` và `doc_id` không được xuất hiện) — câu hỏi và đáp án do người duyệt trước khi dùng làm số đo; test định dạng trong `be/tests/test_eval.py`
- [ ] T029 [US1] Trên VM GCP: chạy `v2_chunker`, index `legal_chunks_v2`, đo SC-003 bằng T028; ghi số đo vào `STATE.md` qua handoff. Cần T026–T028, T030, spec 002 T025, dữ liệu đã duyệt (spec 002 T024) và VM (#35)

**Checkpoint**: US1 qua SC-003 → PR.

---

## Phase 2: User Story 2 - Trích dẫn đọc được và mở được nguồn (P1)

**Goal**: mọi đoạn đưa cho LLM và hiển thị có tên văn bản, số hiệu, Điều kèm tên Điều, link nguồn.

**Independent Test**: 50 chunk ngẫu nhiên trong `legal_chunks_v2` có đủ payload ở data-model.md §7; khối ngữ cảnh có dòng tên Điều.

- [ ] T030 [US2] Sửa `be/ingestion/indexer.py`: với chunk v2, `build_retrieval_text` dựng tiêu đề `{short_name} ({official_number})` + Chương/Mục + `Điều N. {article_title}` trước nội dung (spec 002 data-model.md §6 và FR-005, đoạn "Văn bản dựng cho embedding"; `content` đã có dòng tiêu đề Điều thì không lặp); payload v2 lấy thêm trường meta theo data-model.md §7; kiểm đầu vào và xóa chunk cũ của `doc_id` theo FR-036; đường v1 không đổi; test trong `be/tests/test_indexer_v2.py`
- [ ] T031 [US2] Sửa `be/rag/prompt.py` (và `be/rag/doc_names.py` nếu cần): khi payload có `article_title`, khối ngữ cảnh đưa cho LLM có dòng `Điều N. <tên điều>` trước nội dung khoản, kèm `short_name`, `official_number`, `source_url` để code dựng trích dẫn (constitution I); payload v1 giữ cách cũ; test trong `be/tests/test_prompt_v2.py`

**Checkpoint**: US2 xong → PR.

---

## Phase 3: User Story 3 - Kết quả không lặp, không mất lĩnh vực khác (P2)

**Goal**: một quy định chỉ chiếm một chỗ trong mỗi nhóm nhãn; lĩnh vực dự đoán chỉ cộng điểm.

**Independent Test**: các ca ở research R14, R22 qua với client giả; độ phủ Điều top-5 không dưới 43/45 (SC-004).

- [ ] T035 [US3] Sửa `be/retrieval/retriever.py`: ưu tiên VBHN theo research R14 (bỏ chunk văn bản gốc khi có chunk VBHN ở vị trí giao nhau, lấy dư `k + 5`; bỏ chunk của văn bản sửa đổi khi VBHN đã gộp nó có trong kết quả), đọc payload `consolidates`, `amended_by_ref`. Dùng hàm so vị trí giao nhau của spec 002 T025. Thêm ca vào `be/tests/test_retriever.py`: VBHN `d36k3` và văn bản gốc `d36k2-k4`; hai chunk khác nhóm nhãn thì giữ cả hai; điều khoản chuyển tiếp của văn bản sửa đổi vẫn còn. Cần T027
- [ ] T036 [US3] Trên VM: đo SC-004 bằng `be/eval/run_retrieval.py --collection legal_chunks_v2` so baseline 43/45; xác nhận checksum `legal_chunks` không đổi (FR-009); ghi số đo vào `STATE.md`. Cần T029. So dense với dense + sparse trên cùng các chunk đó (thêm vector sparse theo cách của `be/retrieval/hybrid.py`, vào collection riêng `legal_chunks_v2_hybrid`), cùng top-k và cùng cách rerank, báo riêng bộ câu đủ ý và bộ câu ngắn (spec 003 FR-009); bật cách nào làm mặc định do chủ dự án quyết theo số đo (#98). SC-003, SC-004 đạt thì đề xuất bật `AS_OF_FILTER` mặc định, chủ dự án quyết
- [ ] T061 [US3] Lọc lĩnh vực mềm theo FR-011 và research R22: sửa `be/router/semantic_router.py` (tên lĩnh vực theo `domain` của spec 001), `be/rag/reflection.py` và `be/retrieval/retriever.py`; công tắc `DOMAIN_SOFT_FILTER` (mặc định tắt, tắt thì như cũ), `DOMAIN_BOOST` và `COMMON_K` đọc từ biến môi trường; test trong `be/tests/test_retriever.py` bằng client giả: chunk khác lĩnh vực vẫn có mặt, luôn có chunk `chung`, router không chắc thì điểm không đổi, lĩnh vực do người gọi chỉ định vẫn lọc. Chọn `DOMAIN_BOOST` khi kho có dữ liệu HN và DD. Cần T026, T027

**Checkpoint**: US3 qua SC-004 → PR.

---

## Phase 4: User Story 4 - Lấy checklist theo loại hợp đồng (P2)

**Goal**: spec 007, 011 lấy được quy định theo loại hợp đồng, tại một thời điểm, kèm mức độ.

**Independent Test**: `contract_types = hd_lao_dong` trả Điều 21 BLLĐ 2019 kèm các khoản, mỗi quy định một lần.

- [ ] T039 [US4] Viết `be/retrieval/contract_requirements.py`: `requirements_for(contract_type, as_of)` lọc payload (không qua embedding), trả chunk sắp theo `doc_id`, locator, áp lọc `as_of` của T027 và bỏ trùng VBHN, văn bản gốc của T035; test trong `be/tests/test_contract_requirements.py`: kho có cả văn bản gốc và VBHN thì mỗi quy định ra một lần; mỗi mục trả kèm `loai`, `muc_do`. Cần T026, T027, T035, spec 002 T038

**Checkpoint**: US4 xong → PR.

---

## Phase 5: User Story 5 - Truy xuất án lệ theo gói (P2)

**Goal**: án lệ ở collection riêng, mọi truy vấn khớp trả đủ gói.

**Independent Test**: án lệ 04/2016/AL và án lệ tổng hợp tên giả trả đủ gói (SC-008).

- [ ] T050 [US5] Ghi chunk án lệ vào collection `precedent_chunks_v2` (payload data-model.md §10) và viết `be/retrieval/precedents.py`: `precedent_bundle(chunk_hits, include_facts=False)` trả `PrecedentBundle` (FR-021); test trong `be/tests/test_precedent_bundle.py`. Cần T026, spec 002 T049
- [ ] T062 [US5] Trên VM: lập chỉ mục chunk án lệ của spec 002 T051 vào `precedent_chunks_v2`, đo SC-008; ghi số đo vào `STATE.md`. Cần T050, spec 002 T051
- [ ] T063 [US5] Đợt sau: lập chỉ mục giải đáp vướng mắc vào `guidance_chunks_v2`, bản án công bố vào `precedent_chunks_v2` (data-model.md §10, §11), bản án xếp sau án lệ; test bằng client giả. Cần T050, spec 002 T054

---

## Thứ tự và phụ thuộc

- Viết và test được ngay bằng chunk mẫu trong test; không chờ dữ liệu thật. Bước đo (T029, T036, T062) cần dữ liệu đã duyệt và VM GCP (#35).
- T026 → T027 → T035 → T061 làm tuần tự: ba task sau cùng sửa `be/retrieval/retriever.py`.
- T030, T031 song song với T026, T027 (khác file). T039 sau T035. T050 sau T026.
- Từ spec 002: T025 (hiệu lực cấp chunk và hàm so vị trí giao nhau) trước T027, T035; T038 trước T039; T049 trước T050.
- T027, T035 có logic pháp lý: Opus (high) viết plan chi tiết ở `specs/012-retrieval-v2/notes/<task>.md` trước, rồi giao `implementer`. T026, T030 là việc cơ học.

## Notes

- Mỗi commit trên `ide/*` có trailer `Job: T0xx` và `Agent: <agent>`.
- Không sửa collection `legal_chunks` và đường truy xuất v1 khi công tắc tắt. Không ghi văn bản luật thật vào test.
