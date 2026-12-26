# Feature Specification: Đọc ảnh chụp và bản scan hợp đồng (OCR + VLM)

**Feature Branch**: `009-ocr-vlm`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Ảnh chụp và PDF scan hợp đồng được đọc bằng VLM qua API hoặc OCR chạy cục bộ; văn bản thu được đi vào cùng luồng tách điều khoản. Số liệu bị nghi sai được hiển thị kèm vùng ảnh gốc. Đo CER và CER chữ số."

Nguồn: Doc_for_v2 file 1 (OCR + VLM, H4), file 3 (O1–O3, E5).

## Clarifications

### Session 2026-12-20 (issue #22)

- Q: Đọc tài liệu scan bằng VLM qua API hay OCR cục bộ? → A: Ưu tiên VLM/OCR open-weight tự host trên VM GCP, dự phòng OpenAI vision. Che PII sau khi đã có chữ. Không gửi ảnh tài liệu tới API có máy chủ tại Trung Quốc.

### Session 2026-12-23

- Q: Ảnh chưa che được PII thì có gửi tới OpenAI khi dự phòng không? → A: Không. Ảnh người dùng chỉ đọc bằng model tự host; OpenAI chỉ nhận ảnh giả lập, công khai hoặc đã ẩn danh.
- Q: Văn bản giải đáp vướng mắc của Tòa dạng scan xử lý thế nào? → A: OCR rồi người duyệt đối chiếu từng từ với bản scan trước khi nhập.
- Q: Che PII nằm ở đâu? → A: Có thể xây thành hệ thống riêng: che trước khi gửi API ngoài và che trong câu trả lời trả cho người dùng. Thiết kế thuộc spec 005.

### Session 2026-12-26

- Q: Văn bản quy phạm dạng scan có thuộc spec này không? → A: Có (FR-009).
- Q: Người duyệt đối chiếu văn bản quy phạm dạng scan tới mức nào? → A: Hai model đọc độc lập; người chỉ xem chỗ khác nhau và toàn bộ số, ngày, số hiệu, số Điều/Khoản, bảng. Chấp nhận rủi ro hai model cùng sai một chữ ở phần còn lại (FR-009).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tải ảnh hợp đồng và rà soát như file chữ (Priority: P1)

Luật sư tải ảnh chụp/PDF scan; hệ thống chuyển thành văn bản và tách điều khoản như spec 005, rồi tra soát/rà soát được.

**Why this priority**: Pain point H4; hợp đồng nhận được thường là ảnh/scan.

**Independent Test**: Tập ảnh hợp đồng có nhãn (E5); đo CER.

**Acceptance Scenarios**:

1. **Given** ảnh chụp hợp đồng 3 trang, **When** tải lên, **Then** có danh sách điều khoản và mỗi điều khoản trỏ được về vùng ảnh.

---

### User Story 2 - Đối chiếu con số với ảnh gốc (Priority: P1)

Mỗi con số bị spec 006 nghi sai hiển thị kèm vùng ảnh gốc để người dùng kiểm tra OCR có đọc đúng không.

**Acceptance Scenarios**:

1. **Given** sai lệch tổng thanh toán từ tài liệu scan, **When** xem chi tiết, **Then** thấy vùng ảnh chứa từng con số.

---

### User Story 3 - So sánh các phương án đọc ảnh tự host (Priority: P3)

Có số CER, CER chữ số, chi phí và thời gian của ít nhất hai phương án tự host, lấy OpenAI vision làm mốc, trên cùng tập ảnh giả lập.

### Edge Cases

- Model tự host không sẵn sàng (VM tắt, lỗi): với ảnh người dùng, báo chưa đọc được và cho thử lại; không tự chuyển sang API ngoài.
- Ảnh nghiêng, mờ, nhiều cột: báo chất lượng thấp.
- PDF trộn trang có lớp chữ và trang scan.
- PDF có lớp chữ nhưng là chữ do máy khác OCR: xử lý như scan (FR-004).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST chuyển ảnh/PDF scan thành văn bản có vị trí (trang, vùng) cho từng dòng.
- **FR-002**: Văn bản thu được MUST đi vào cùng luồng tách điều khoản và che PII của spec 005.
- **FR-003**: Mỗi con số trích từ tài liệu scan MUST giữ liên kết tới vùng ảnh gốc.
- **FR-004**: Hệ thống MUST dùng lớp chữ khi PDF có lớp chữ dùng được, xét theo từng trang. Lớp chữ do máy khác OCR đè lên ảnh scan (`scan_co_chu`) hoặc vỡ font (`loi_font`) MUST NOT được dùng; trang đó phải OCR lại (spec 001 FR-012, spec 002 FR-025; chủ dự án duyệt 2026-12-26).
- **FR-005**: Phương án đọc ảnh MUST chọn được qua cấu hình; mặc định là VLM/OCR open-weight tự host, dự phòng OpenAI vision trong giới hạn của FR-006. Model cụ thể chọn theo số đo của User Story 3.
- **FR-006**: Ảnh tài liệu người dùng MUST NOT gửi tới API ngoài, kể cả khi model tự host lỗi. OpenAI vision chỉ nhận ảnh giả lập, mẫu công khai hoặc đã ẩn danh. Ảnh tài liệu người dùng MUST NOT gửi tới API có máy chủ tại Trung Quốc (constitution VI).
- **FR-007**: PII MUST được che ngay sau khi có chữ, trước mọi lời gọi API ngoài, và được quét lại trong câu trả lời trả cho người dùng, bằng cùng cơ chế che của spec 005 (FR-005, FR-007).
- **FR-008**: Văn bản giải đáp vướng mắc dạng scan (spec 001 FR-026, spec 002 FR-023) MUST được OCR giữ ngắt trang, rồi người duyệt đối chiếu từng từ với bản scan trước khi nhập. Đây là văn bản công khai nên FR-006 không áp dụng.
- **FR-009**: Văn bản quy phạm dạng `scan`, `scan_co_chu`, `loi_font`, và các trang scan của file `lan_lon` (spec 002 FR-013, FR-025) MUST được OCR giữ ngắt trang, bảng ở dạng bảng Markdown, rồi đi tiếp từ B2 với `text_source = ocr` (chủ dự án duyệt 2026-12-26). FR-006 không áp dụng vì là văn bản công khai. Bản chữ MUST được đối chiếu trước khi B5 duyệt, theo hai bước (chủ dự án chốt 2026-12-26): hai model khác họ đọc độc lập, không thấy kết quả của nhau, rồi máy so hai bản; người xem trên bản scan **mọi chỗ hai bản khác nhau** và **toàn bộ** số, ngày, số hiệu, số Điều/Khoản/điểm và bảng, kể cả khi hai bản giống nhau. Kết quả xem được ghi lại theo từng chỗ. Còn chỗ chưa xem thì MUST NOT duyệt. Văn bản giải đáp vẫn đối chiếu từng từ (FR-008).

### Key Entities

- **PageImage**: trang, ảnh, chất lượng.
- **OcrSpan**: văn bản, vùng (bbox), độ tin cậy.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: CER và CER chữ số đo được trên tập ảnh có nhãn; mục tiêu CER chữ số ≤ 1%.
- **SC-002**: 100% con số bị nghi sai từ tài liệu scan có vùng ảnh hiển thị.

## Assumptions

- Mức ưu tiên P1 trong file 3; làm ở bước 4, sau tra soát và rà soát.
- Cơ chế che PII có thể tách thành hệ thống riêng dùng chung cho mọi luồng; spec này chỉ gọi, không thiết kế.
- Tập ảnh đánh giá do nhóm tự chụp từ hợp đồng tự soạn.
