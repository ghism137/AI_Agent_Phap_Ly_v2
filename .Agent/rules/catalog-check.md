# Luật kiểm danh mục

Áp dụng khi tạo, sửa hay kiểm `Data/danh_muc/*.csv` (`catalog.csv`, `an_le.csv`, `giai_dap.csv`, `ban_an.csv`). Mỗi luật sinh từ một lỗi
đã gặp. Quy trình và cách gắn nhãn: `docs/kiem-danh-muc.md`. Chuẩn cho người tải: file 4 trên Drive.

## 1. Thế nào là đúng

Một dòng chỉ được coi là đúng khi **đủ** (không thiếu phần nào của giá trị) và **chính xác** (trùng nguồn). Đúng vài ký tự đầu là sai.

| # | Luật | Lỗi đã gặp |
|---|---|---|
| R1 | Số hiệu trùng từng ký tự với nguồn: số, năm, loại, cơ quan, dấu | Ghi 22/VBHN-VPQH trong khi bản đúng là 40/VBHN-VPQH |
| R2 | VBHN ghi số của chính nó, ngày ký, tên luật gốc. Bản ký từ 01/07/2026 có năm trong số (`212/2026/VBHN-LQ-VPQH`), bản trước đó giữ số cũ | Tên ghi "VBHN mới nhất" nhưng số là của luật gốc |
| R3 | Luôn tìm VBHN mới hơn số đang ghi. Bản mới gộp cả phần chưa áp dụng thì giữ hai dòng | CH-70, HN-22, DD-26 ghi bản cũ |
| R4 | Khớp cả loại văn bản và ngày, không chỉ số | 52/2026/QH16 vừa là luật vừa là nghị quyết; số VBHN lặp giữa các năm; hai văn bản giải đáp cùng số 01/GĐ-TANDTC |
| R5 | Ngày ký lấy từ văn bản, không lấy ngày đăng, ngày hiệu lực, ngày công báo | LD-15b ghi 01/2026, đúng là 02/02/2026 |
| R6 | Mỗi dòng một văn bản; một văn bản một dòng | CH-05, 06, 09 gộp nhiều văn bản; CH-21 và CH-67 cùng một luật |
| R7 | Link là trang văn bản hoặc file gốc trên cổng chính thống. Không có thì để trống | LD-120 từng dẫn tới bài giới thiệu; nhiều link trỏ cả số Công báo |
| R8 | "Bị thay thế" phải có câu bãi bỏ. Đọc rõ là toàn bộ hay một phần | NĐ 111/2022 bị ghi hết toàn bộ, thật ra chỉ hết phần đơn vị sự nghiệp công lập |
| R9 | Chưa đủ căn cứ về hiệu lực: ghi `chua_xac_dinh`, không để trống, không suy từ việc "không thấy bản thay thế" | |
| R10 | Các cột của một dòng phải hợp nhau: hết hiệu lực toàn bộ và chưa có file thì `bo_qua`; `da_tai` thì phải có file | LD-32 hết toàn bộ nhưng vẫn ghi "Tải" |
| R11 | Đối chiếu file bằng số hiệu **trong nội dung**, không bằng tên file | LD-22 bị báo thiếu file vì file tên `VBPLHN2026.docx` |

Riêng tài liệu xét xử:

- **Bản án:** số chỉ duy nhất trong một tòa. Khớp đủ tòa, số, ngày, quan hệ tranh chấp. Kiểm bản án có bị hủy, sửa ở cấp trên không.
- **Án lệ:** mã `số/năm/AL`; ngày cần ghi là ngày áp dụng theo quyết định công bố, khác ngày Hội đồng Thẩm phán thông qua.
- **Giải đáp:** mã phải có năm; kiểm văn bản sau có bổ sung, thay phần nào không.

## 2. Cách tra

1. **Tra mù:** không đưa cho model giá trị đang cần kiểm (tên, ngày, link, status, số VBHN). Đưa giá trị ra thì model có xu hướng xác nhận lại.
2. **Hai lượt độc lập**, khác hãng model, không đọc kết quả của nhau hay danh mục. Người làm ra danh mục không được là lượt duy nhất.
3. **Hỏi cả hai chiều:** từng dòng có đúng không, và danh mục có **thiếu** văn bản nào không (văn bản mới hơn, văn bản sửa đổi, án lệ mới).
4. **Chỉ chép, không đoán:** URL, số, tên chép từ kết quả tìm kiếm. Không ghép URL. Không thấy thì để trống và ghi lý do.
5. **Lỗi công cụ không phải là "không tìm thấy".** Tìm kiếm báo lỗi thì đổi truy vấn, vẫn lỗi thì ghi `loi_cong_cu` để tra lại.
6. **Kiểm đầu ra bằng máy:** file kết quả có tồn tại, đủ mã, không thừa mã, đúng kiểu ngày. Lệnh thoát 0 không chứng minh đã có kết quả.
7. Không dùng công cụ tự động mở cổng nhà nước, cổng tòa án; chỉ dùng công cụ tìm kiếm. Trang phải mở mới biết thì đưa người duyệt.

## 3. Chốt kết quả

- So từng trường bằng code. Hai lượt khớp nhau, khớp danh mục và có nguồn chính thống: đạt. Mọi trường hợp khác vào danh sách cho người
  duyệt, nêu giá trị danh mục, giá trị từng lượt và link.
- Model duyệt (Opus) chỉ gộp, loại nhiễu cách viết và đề xuất. Không tự chốt số hiệu, ngày, hiệu lực khi hai lượt khác nhau.
- Hai lượt cùng dẫn trang tư nhân vẫn là chưa xác minh.
- Chỉ sửa danh mục sau khi người duyệt chốt. Sao lưu, sửa bằng script, so lại đúng những ô định sửa, ghi `LOG.md`, đồng bộ Drive.
- Trước khi ghi: kiểm Excel có đang mở file, và so với bản sao gần nhất để không đè lên chỗ người khác vừa sửa.
- Gặp loại lỗi mới: thêm một dòng vào bảng trên, và thêm ca vào `be/intake/check_catalog.py` nếu máy kiểm được.
