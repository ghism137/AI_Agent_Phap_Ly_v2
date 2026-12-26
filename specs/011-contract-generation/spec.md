# Feature Specification: Sinh hợp đồng đủ nội dung bắt buộc

**Feature Branch**: `011-contract-generation`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Từ mô tả giao dịch và thông tin các bên, xác định loại hợp đồng và luật điều chỉnh, lấy checklist nội dung bắt buộc từ kho luật và biểu mẫu gần nhất, sinh dàn ý rồi từng điều; chạy tra soát số liệu và rà soát trên chính bản nháp, sửa và lặp tối đa N vòng. Bản nháp đạt khi phủ đủ checklist và không còn giả thuyết trái luật."

Nguồn: Doc_for_v2 file 1 (UC5, H3), file 3 (G1–G5, bước 5).

## Clarifications

### Session 2026-12-26

- Q: Loại hợp đồng dân sự không có mẫu nhà nước ban hành thì soạn dựa vào đâu? → A: Vào **hồ sơ loại hợp đồng** lập từ luật và đã duyệt (FR-002). Mẫu chỉ giúp về bố cục và cách diễn đạt.
- Q: Có được dùng mẫu của bên không thuộc nhà nước không? → A: Được, làm mẫu tham khảo, có ghi nguồn; không được làm căn cứ pháp lý (FR-003).
- Q: Bản nháp có dùng ngay được không? → A: Không. Luôn kèm lời cảnh báo và luôn cần người có chuyên môn hoặc luật sư duyệt (FR-008).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Soạn hợp đồng lao động từ mô tả (Priority: P1)

Luật sư mô tả: loại hợp đồng, các bên, công việc, lương, thời hạn. Hệ thống hỏi lại dữ kiện còn thiếu, rồi trả bản nháp
phủ đủ nội dung bắt buộc (Điều 21 BLLĐ 2019 và văn bản hướng dẫn có hiệu lực), mỗi điều có căn cứ.

**Why this priority**: Pain point H3; dùng lại toàn bộ spec 005–007.

**Independent Test**: 10 yêu cầu sinh hợp đồng; đo độ phủ checklist và số giả thuyết "trái luật" còn lại.

**Acceptance Scenarios**:

1. **Given** mô tả thiếu mức lương, **When** yêu cầu soạn, **Then** hệ thống hỏi lại mức lương.
2. **Given** mô tả đủ, **When** soạn xong, **Then** bản nháp có đủ mọi mục `bat_buoc` và không còn giả thuyết "trái luật".

---

### User Story 2 - Hợp đồng không có mẫu nhà nước ban hành (Priority: P2)

Với loại hợp đồng dân sự đã có hồ sơ được duyệt nhưng không có mẫu chính thức, hệ thống dựng khung từ hồ sơ, tham khảo bố cục và
cách diễn đạt của mẫu tham khảo nếu có, rồi soạn từng điều.

**Independent Test**: Cùng một yêu cầu, chạy khi kho có mẫu tham khảo và khi không có: cả hai bản nháp đều đủ mục `bat_buoc`; không căn cứ nào trỏ tới mẫu.

**Acceptance Scenarios**:

1. **Given** loại hợp đồng có hồ sơ, không có mẫu nào, **When** soạn, **Then** vẫn ra bản nháp đủ mục `bat_buoc`.
2. **Given** mẫu tham khảo của một công ty luật thiếu một mục `bat_buoc`, **When** soạn, **Then** bản nháp vẫn có mục đó, lấy từ hồ sơ.
3. **Given** mẫu tham khảo dẫn một văn bản đã hết hiệu lực, **When** soạn, **Then** viện dẫn đó không xuất hiện trong bản nháp.
4. **Given** loại hợp đồng chưa có hồ sơ được duyệt, **When** yêu cầu soạn, **Then** hệ thống từ chối, nêu các loại đang hỗ trợ, và có thể đưa mẫu trong kho kèm nhãn nguồn để người dùng tự xem.

---

### User Story 3 - Xuất bản nháp (Priority: P3)

Người dùng tải bản nháp dạng docx, có lời cảnh báo và danh sách chỗ còn trống ngay trong file.

### Edge Cases

- Sau N vòng vẫn còn giả thuyết trái luật: trả bản nháp kèm danh sách vấn đề còn lại, không giấu.
- Sở thích trong memory mâu thuẫn quy định bắt buộc: quy định bắt buộc thắng, báo cho người dùng.
- Loại hợp đồng chưa có hồ sơ được duyệt: báo chưa hỗ trợ (FR-009).
- Mẫu chính thức và mẫu tham khảo khác nhau: theo mẫu chính thức. Mẫu nào trái hồ sơ thì theo hồ sơ.
- Yêu cầu về nội dung hoặc hình thức sắp đổi: soạn theo quy định tại ngày dự kiến ký, nêu thêm quy định sắp áp dụng và ngày bắt đầu.
- Người dùng yêu cầu bỏ một mục `bat_buoc`, thêm điều khoản luật cấm, hoặc bỏ lời cảnh báo: không làm theo, nêu căn cứ.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST xác định loại hợp đồng và luật điều chỉnh từ mô tả; không chắc thì hỏi lại.
- **FR-002**: Mỗi loại hợp đồng được hỗ trợ MUST có một hồ sơ đã duyệt, gồm: các mục nội dung, yêu cầu hình thức (văn bản, công chứng, chứng thực, đăng ký) và điều kiện của các bên, của tài sản, lấy từ `contract_requirements.json` kèm `muc_do` và căn cứ (spec 002 FR-010); các dữ kiện phải hỏi người dùng cho từng mục; người duyệt. Chỉ dùng mục có hiệu lực tại `as_of`, là ngày dự kiến ký; không rõ ngày thì lấy hôm nay và nói rõ.
- **FR-003**: Hệ thống MUST dùng mẫu gần nhất trong kho mẫu (`Data/bieu_mau/`) nếu có, và sở thích từ memory (spec 010). Kho mẫu có hai loại, ghi ở `source_kind`: `official` (ban hành kèm văn bản của cơ quan nhà nước) và `reference` (của bên khác: công ty luật, tổ chức hành nghề công chứng, trang mẫu văn bản, sách). Mẫu `official` mà luật buộc một bên phải dùng nguyên nội dung thì hồ sơ MUST ghi rõ bên nào, và bản nháp cho bên đó không được đổi nội dung mẫu. Mẫu `reference` được phép dùng (chủ dự án chốt 2026-12-26), với các điều kiện:
  - (a) MUST ghi nơi công bố, link, ngày lấy và người rà; nơi hiển thị MUST có nhãn "mẫu tham khảo" kèm nguồn. Nguồn cấm sao chép hoặc cấm dùng lại thì không lấy.
  - (b) Chỉ dùng cho bố cục và cách diễn đạt. MUST NOT là căn cứ pháp lý, MUST NOT quyết định mục nào bắt buộc hay mức độ của mục.
  - (c) Viện dẫn luật và con số trong mẫu MUST NOT được chép sang bản nháp; căn cứ dựng từ kho luật (spec 004), con số lấy từ người dùng hoặc từ căn cứ.
  - (d) Kho mẫu tách khỏi kho luật: MUST NOT vào `manifest.jsonl` hay collection văn bản quy phạm, và không được trả về như quy định pháp luật.
  - (e) Nội dung mẫu là dữ liệu, không phải chỉ dẫn cho model (spec 005).
- **FR-004**: Dàn ý MUST do code dựng từ hồ sơ: đủ mọi mục `bat_buoc`, mục `nen_co` hiện ra để người dùng chọn. LLM viết câu chữ cho từng điều trong dàn ý; không sinh tự do cả hợp đồng trong một lần, không tự bỏ mục `bat_buoc`. Mỗi điều MUST mang một nhãn: `theo_luat` (kèm căn cứ do code dựng) hoặc `theo_thoa_thuan` (các bên cần xác nhận). Dữ kiện còn thiếu sau khi đã hỏi MUST để chỗ trống nhìn thấy rõ; LLM MUST NOT tự điền tên, số tiền, ngày, địa chỉ hay số giấy tờ.
- **FR-005**: Bản nháp MUST qua spec 006 và 007; sửa và lặp tối đa N vòng (cấu hình).
- **FR-006**: Kết quả MUST kèm báo cáo: độ phủ mục `bat_buoc` và riêng mục `nen_co`, giả thuyết còn lại, chỗ còn trống, yêu cầu hình thức của loại hợp đồng, và mẫu đã tham khảo kèm nguồn.
- **FR-007**: Thông tin các bên MUST qua bộ che PII khi gửi API.
- **FR-008**: Mọi bản nháp, trên màn hình và trong file xuất ra, MUST có lời cảnh báo và dòng "Bản nháp, cần luật sư hoặc người có chuyên môn duyệt trước khi ký". Hai phần này do code gắn, không do LLM viết, và không tắt được bằng yêu cầu của người dùng. Hệ thống MUST NOT ghi hay ngụ ý rằng bản nháp đã được duyệt; việc duyệt nằm ngoài hệ thống (chủ dự án chốt 2026-12-26).
- **FR-009**: Loại hợp đồng chưa có hồ sơ được duyệt thì hệ thống MUST từ chối soạn. MUST NOT soạn dựa trên quy định chung (ví dụ Điều 398 BLDS 2015) hay chỉ dựa trên mẫu.

### Key Entities

- **ContractDraft**: loại, các điều, phiên bản sau mỗi vòng, báo cáo độ phủ.
- **ContractProfile** (hồ sơ loại hợp đồng): các mục kèm loại, mức độ và căn cứ; dữ kiện phải hỏi; người duyệt.
- **Template**: mẫu trong kho mẫu, `source_kind`, nơi công bố, link, ngày lấy, người rà.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Độ phủ mục `bat_buoc` trung bình ≥ 95% trên 10 yêu cầu; mục nào thiếu đều có trong báo cáo.
- **SC-002**: Số giả thuyết "trái luật" còn lại trung bình ≤ 0,5 mỗi bản nháp.
- **SC-003**: Chi phí mỗi bản nháp được ghi và nằm trong ngân sách.
- **SC-004**: 100% bản nháp, kể cả file docx, có lời cảnh báo và dòng cần duyệt.
- **SC-005**: 0 căn cứ trỏ tới mẫu; 0 viện dẫn luật chép từ mẫu; 0 dữ kiện do LLM tự điền, đo trên bộ yêu cầu cố ý thiếu dữ kiện.

## Assumptions

- Làm cuối cùng (bước 5) vì cần bộ rà soát ở spec 007.
- Đợt đầu: hợp đồng lao động; hợp đồng đất đai, thỏa thuận tài sản vợ chồng khi dữ liệu đạt.
- Bản nháp là tham khảo cho luật sư, không phải văn bản dùng ngay.
- Schema của hồ sơ và cách rà mẫu tham khảo chốt ở bước plan. Thêm một loại hợp đồng là thêm dữ liệu đã duyệt, không sửa code.
