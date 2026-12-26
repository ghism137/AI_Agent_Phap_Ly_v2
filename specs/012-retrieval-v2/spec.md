# Feature Specification: Lập chỉ mục và truy xuất v2 — đúng thời điểm, không lặp, đủ lĩnh vực

**Feature Branch**: `012-retrieval-v2`

**Created**: 2026-12-26

**Status**: Draft

**Input**: Tách từ spec 002, chủ dự án duyệt 2026-12-26: đưa chunk vào Qdrant kèm hiệu lực và định danh; truy xuất theo `as_of`; chọn văn bản hợp nhất; lọc lĩnh vực mềm; lấy checklist theo loại hợp đồng; trả án lệ theo gói.

Nguồn: spec 002 trước khi tách; Doc_for_v2 file 2, file 3 (D1–D3, D7: phần truy xuất), file 5 (S5); issue #93, #95, #97, #98.

**Cách đánh số.** FR, SC, User Story, task, mục research và mục data-model chuyển từ spec 002 **giữ nguyên số**, để commit và issue cũ vẫn tra được; vì vậy dãy số ở
đây có chỗ trống. Phần mới đánh tiếp: FR từ FR-036, task từ T062. Mã không ghi spec là của spec này; mã của spec 002 luôn ghi "spec 002". FR-007, FR-010, FR-035 và
SC-008 có ở cả hai spec: phần dữ liệu ở 002, phần truy xuất ở đây.

## Ranh giới với spec 002

| | |
|---|---|
| Đầu vào | File chunk của `v2_chunker` (mỗi chunk đạt `chunk.schema.json` của spec 001), `manifest.jsonl` và meta, `relations.jsonl`, `contract_requirements.json` |
| Đầu ra | Các collection trong Qdrant; kết quả truy xuất có nhãn hiệu lực, dùng cho spec 004, 007, 011 |
| Không làm | Đọc file văn bản, chia lại chunk, tự đổi `valid_from`, `valid_to` hay thẻ. Sai ở đâu thì sửa ở spec 002 rồi lập chỉ mục lại |

Đổi trường của chunk hoặc cách ghi `locator` ở spec 002 thì phải xem lại FR-003, FR-007, FR-036 ở đây.

## Clarifications

### Session 2026-12-25 (issue #98, chuyển từ spec 002)

- Q: Router lĩnh vực lọc cứng hay lọc mềm? → A: Lọc mềm: cộng điểm cho lĩnh vực dự đoán, không loại lĩnh vực khác, luôn tìm cả nhóm văn bản dùng chung (FR-011).
- Q: Có bật tìm kiếm lai dense + sparse không? → A: Chưa. Đo trên kho mới ở T036, so dense với dense + sparse, trên cả câu đủ ý và câu ngắn; không đo kho cũ. ColBERT xem lại sau khi có số đo.

### Session 2026-12-26

- Q: Tách spec 002 ở đâu? → A: Ở file chunk đã sinh ra. Từ file tải tay tới file chunk là spec 002; từ file chunk tới kết quả truy xuất là spec này (chủ dự án duyệt).

## User Scenarios & Testing *(mandatory)*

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
7. **Given** một Điều ngắn của VBHN có hai Khoản, là hai chunk vì quan hệ đã duyệt chỉ sửa Khoản 2 từ 2027-03-01 (spec 002 FR-031), **When** truy xuất ngày 2027-01-01, **Then** Khoản 1 nhãn `dang_hieu_luc`, Khoản 2 nhãn `sap_hieu_luc` kèm ngày.
8. **Given** VBHN có Khoản 2 đã sửa, áp dụng từ 2027-03-01, và kho không có văn bản nào chứa chữ đang áp dụng của Khoản đó, **When** truy xuất ngày 2027-01-01, **Then** chunk Khoản 2 được trả với nhãn `sap_hieu_luc` và cờ `thieu_ban_hien_hanh`.

---

### User Story 2 - Trích dẫn đọc được và mở được nguồn (Priority: P1)

Mọi đoạn đưa cho LLM và hiển thị có tên văn bản chính thức, số hiệu, Điều (kèm tên Điều)/Khoản/Điểm và đường dẫn nguồn chính thống. Dữ liệu
để dựng các phần này do spec 002 bảo đảm (spec 002 SC-002).

**Why this priority**: Vấn đề 5–6 của file 2; luật sư cần đối chiếu bản gốc.

**Independent Test**: Lấy ngẫu nhiên 50 chunk trong `legal_chunks_v2`; payload đủ các trường ở data-model §7, và khối ngữ cảnh dựng cho LLM có tên văn bản, số hiệu, tên Điều.

**Acceptance Scenarios**:

1. **Given** chunk Khoản 2 Điều 36 BLLĐ, **When** đưa cho LLM, **Then** nội dung có dòng "Điều 36. <tên điều>" trước nội dung khoản.

---

### User Story 3 - Kết quả không lặp, không mất lĩnh vực khác (Priority: P2)

Cùng một quy định không chiếm nhiều chỗ trong top-k vì có cả văn bản gốc, văn bản sửa đổi và VBHN. Câu hỏi chạm hai lĩnh vực vẫn có căn cứ của cả hai.

**Why this priority**: Chỗ trong top-k có hạn; chunk lặp hoặc lọc nhầm lĩnh vực làm mất điều luật cần trích.

**Independent Test**: Test với client giả cho từng ca ở research R14 và R22; độ phủ Điều top-5 không dưới 43/45 (SC-004).

**Acceptance Scenarios**:

1. **Given** VBHN có chunk `d36k3` và văn bản gốc có chunk `d36k2-k4`, cùng nhãn hiệu lực, **When** truy xuất, **Then** chỉ còn chunk của VBHN.
2. **Given** hai chunk đó khác nhãn (`dang_hieu_luc` và `sap_hieu_luc`), **When** truy xuất, **Then** giữ cả hai.
3. **Given** router đoán lĩnh vực đất đai cho câu hỏi chia nhà đất khi ly hôn, **When** truy xuất với lọc mềm bật, **Then** chunk hôn nhân gia đình không bị loại, và nhóm văn bản dùng chung luôn được tìm.

---

### User Story 4 - Lấy checklist theo loại hợp đồng (Priority: P2)

Spec 007 và 011 lấy được các quy định về nội dung, hình thức, điều kiện của một loại hợp đồng tại một thời điểm, kèm mức độ bắt buộc.

**Independent Test**: Truy vấn theo `contract_types = hd_lao_dong` trả đúng các điều đã gắn thẻ.

**Acceptance Scenarios**:

1. **Given** loại `hd_lao_dong`, **When** lấy checklist, **Then** có Điều 21 BLLĐ 2019 kèm các khoản nội dung, mức `bat_buoc`.
2. **Given** kho có cả văn bản gốc và VBHN, **When** lấy checklist, **Then** mỗi quy định ra một lần.

---

### User Story 5 - Truy xuất án lệ theo gói (Priority: P2)

Một chunk án lệ khớp kéo theo cả gói: thẻ án lệ, Nội dung án lệ, Nhận định, Quyết định. Nội dung vụ án chỉ thêm khi cần so tình tiết.

**Why this priority**: Án lệ không phải văn bản quy phạm; đọc rời một đoạn dễ hiểu sai, nên luôn hiện kèm lập luận và kết quả của vụ gốc (spec 002 User Story 5).

**Independent Test**: Án lệ 04/2016/AL và một án lệ tổng hợp tên giả: mọi truy vấn khớp đều trả đủ gói (SC-008).

**Acceptance Scenarios**:

1. **Given** câu hỏi khớp một chunk Nhận định, **When** truy xuất án lệ, **Then** kết quả có thẻ án lệ, Nội dung án lệ, Nhận định và Quyết định của cùng án lệ, ghi rõ đó là án lệ (không phải văn bản quy phạm).

### Edge Cases

- VBHN và văn bản gốc cùng có trong kho: VBHN ưu tiên khi truy xuất (file 5, S5); không nhân đôi top-k, kể cả khi hai bên chia chunk khác nhau (`d36k3` và `d36k2-k4`).
- Văn bản `chua_co_hieu_luc`: được truy xuất với nhãn `sap_hieu_luc` nếu có hiệu lực trong 12 tháng kể từ ngày hỏi (FR-004); không bao giờ trả như đang áp dụng tại `as_of`.
- Văn bản gốc được bổ sung, hoặc bị sửa ở một điểm, mà kho chưa có VBHN gộp phần đó: chunk cũ vẫn được trả, kèm quy định sửa đổi (FR-004, spec 002 research R12).
- Có quy định sắp hiệu lực mà kho không có bản đang áp dụng của cùng vị trí: vẫn trả, kèm cờ `thieu_ban_hien_hanh` (FR-035).
- Collection cũ `legal_chunks` phải giữ nguyên để so sánh (không ghi đè).
- Lập chỉ mục lại nhiều lần cho cùng kết quả (id xác định), không sót chunk của lần trước (FR-036).
- Công tắc tắt: truy xuất chạy như v1.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-003**: Payload Qdrant MUST chứa các trường cần lọc và trích dẫn: hiệu lực, định danh, nguồn, article_title, groups, contract_types.
- **FR-004**: Truy xuất MUST nhận tham số `as_of` và trả hai nhóm, mỗi chunk kèm `hieu_luc` và `valid_from`: `dang_hieu_luc` (`valid_from ≤ as_of`, `valid_to` rỗng hoặc `≥ as_of`) và `sap_hieu_luc` (`as_of < valid_from ≤` ngày hỏi + 12 tháng; ngày hỏi là ngày chạy truy vấn). Nhóm `sap_hieu_luc` chỉ có khi `as_of` là ngày hỏi hoặc sau đó; hỏi về quá khứ thì nhóm này rỗng (chủ dự án chốt 2026-12-25, #93). Nhóm `sap_hieu_luc` có số lượng riêng, không chiếm chỗ của nhóm `dang_hieu_luc`. Chunk của văn bản gốc còn dùng dù đã bị sửa một phần (spec 002 research R12) MUST được trả kèm chunk của quy định sửa đổi, khi quy định đó thuộc một trong hai nhóm. Chunk đã hết hiệu lực tại `as_of` không được trả. `status` MUST NOT là điều kiện lọc hay trừ điểm: `con_hieu_luc`, `het_hieu_luc_mot_phan`, `chua_xac_dinh` ngang nhau (spec 001 FR-029).
- **FR-007**: VBHN và văn bản gốc MUST NOT cùng chiếm top-k cho cùng một quy định; văn bản sửa đổi và VBHN đã gộp nó cũng vậy. Cùng một quy định được xét theo **vị trí giao nhau** (định nghĩa: spec 002 research R14), không đòi `locator` trùng hệt (chủ dự án duyệt 2026-12-26). Văn bản gốc và VBHN cùng có trong index; chọn theo hiệu lực tại thời điểm hỏi (research R14, data-model §12).
- **FR-009**: Bước lập chỉ mục MUST ghi vào collection mới (ví dụ `legal_chunks_v2`) với checksum, không thay đổi collection cũ.
- **FR-010**: Hệ thống MUST lấy được danh sách quy định theo loại hợp đồng (`contract_types`) và `as_of`, từ dữ liệu đã duyệt ở spec 002 FR-010. Danh sách không lặp một quy định hai lần (chủ dự án duyệt 2026-12-26); mỗi mục trả kèm `loai`, `muc_do`. Lấy bằng lọc payload, không qua embedding.
- **FR-011**: Lĩnh vực do router dự đoán MUST NOT là điều kiện loại chunk; nó chỉ cộng điểm cho chunk của lĩnh vực đó. Nhóm văn bản dùng chung (`domain = chung`) MUST luôn được tìm, dù router dự đoán lĩnh vực nào (chủ dự án chốt 2026-12-25, #98). Router không chắc thì không cộng điểm. Lĩnh vực do người gọi chỉ định vẫn là bộ lọc, như hiện nay. Mức cộng đo khi kho có dữ liệu hôn nhân gia đình và đất đai; tính năng sau công tắc mặc định tắt (research R22, T061).
- **FR-021**: Chunk án lệ MUST ghi vào collection riêng (ví dụ `precedent_chunks_v2`), không trộn với văn bản quy phạm; truy xuất án lệ MUST trả cả gói của án lệ khớp (thẻ, Nội dung án lệ, Nhận định, Quyết định; Nội dung vụ án khi cần so tình tiết) và câu trả lời MUST ghi rõ đó là án lệ, phần nào là Nội dung án lệ. Bản án công bố (spec 002 FR-024) dùng chung collection này và xếp sau án lệ.
- **FR-035**: Khi kho không có chunk nào mang chữ đang áp dụng ở vị trí giao nhau với một chunk `sap_hieu_luc` của quan hệ `amends` hoặc `replaces`, chunk đó MUST mang cờ `thieu_ban_hien_hanh` (chủ dự án duyệt 2026-12-26). Nội dung bổ sung mới (`supplements`) không có bản trước nên không mang cờ. Cách nêu trong câu trả lời: spec 004. Cảnh báo trong báo cáo nhập: spec 002 FR-035.
- **FR-036**: Bước lập chỉ mục MUST chỉ nhận file chunk do spec 002 sinh. Chunk không đạt `chunk.schema.json`, hoặc có `doc_id` không có trong `manifest.jsonl`, thì dừng trước khi ghi, không ghi một phần (constitution V). Lập chỉ mục lại một văn bản MUST xóa mọi chunk cũ của `doc_id` đó trước khi ghi, để không sót mảnh của lần chia trước.

### Key Entities

- **Kết quả truy xuất**: chunk kèm `hieu_luc`, `valid_from`, điểm, và cờ `thieu_ban_hien_hanh` nếu có (data-model §13).
- **PrecedentBundle**: gói trả về khi một chunk án lệ khớp: thẻ, Nội dung án lệ, Nhận định, Quyết định (và Nội dung vụ án khi cần).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-003**: Trên bộ câu hỏi văn bản đã bị thay (E8), tỷ lệ trích văn bản hết hiệu lực (stale rate) với `as_of` hôm nay bằng 0.
- **SC-004**: Độ phủ Điều top-5 trên bộ golden retrieval lao động (câu đủ ý) không giảm so với baseline (43/45 trước v2). Đo cả dense và dense + sparse, thêm bộ câu ngắn của spec 003 FR-009; bộ câu ngắn chưa có baseline nên lần đầu chỉ ghi số đo (#98).
- **SC-008**: 100% truy xuất án lệ trả đủ gói.

## Chưa quyết

Hai việc dưới đây thuộc truy xuất, chủ dự án chưa chốt; không tự chọn khi làm task:

- **#97, thời gian trong câu hỏi**: lấy `as_of` từ câu hỏi thế nào, câu hỏi có nhiều ngày thì ngày nào quyết định, mốc tương lai xa hơn 12 tháng, khi nào hỏi lại. Spec này chỉ nhận `as_of` đã xác định.
- **#95, thông tư và nghị định đứng trước luật**: trả luật kèm văn bản hướng dẫn, giới hạn số chunk mỗi văn bản, hay chỉ rerank.

## Assumptions

- BGE-M3 dense giữ làm mặc định; hybrid vẫn tắt trừ khi đo lại tốt hơn.
- Truy xuất theo liên kết (đi thêm một bước qua `cross_refs` và `relations.jsonl`) chưa làm ở đợt đầu; khi làm: giới hạn số chunk, vẫn lọc `as_of`, sau công tắc mặc định tắt, chỉ bật khi đo có lợi trên bộ câu hỏi cần nhiều văn bản. Chưa dùng cơ sở dữ liệu đồ thị (chủ dự án chốt 2026-12-25).
- Đợt đầu: văn bản lao động và `chung`, rồi án lệ. Giải đáp vướng mắc và bản án công bố lập chỉ mục ở đợt sau (T063), khi spec 002 T054, T055 xong.
- Bộ so tình huống án lệ thuộc spec của các use case dùng nó; ở đây chỉ trả đủ gói.
