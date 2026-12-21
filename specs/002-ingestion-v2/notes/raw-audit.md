# T044: Đánh giá file raw trong kho Data_Raw_n_Processing

Giao cho: Gemini Flash trên Antigravity (việc đọc và phân loại, không cần model mạnh).
Lời giao việc dán vào Antigravity là mục "Lời giao việc" dưới đây, nguyên văn.

## Vì sao

Kho `Data/Data_Raw_n_Processing/data/raw/` có 357 file do Phase 1 tải về (luật lao động và văn bản liên quan). Nguồn
không ghi đủ: 91 file chưa đăng ký, phần lớn thiếu link nguồn. Trước khi đưa vào luồng nhập văn bản (B1–B5), cần biết
file nào **dùng được** và file nào **bỏ**. Không giữ loại "cũ/mới": file dùng được sẽ chuyển vào thư mục nhận của danh
mục, file bỏ sẽ bị xóa.

## Đầu vào

- Bảng: `Data/Data_Raw_n_Processing/danh_gia_raw.csv` (UTF-8 BOM, 357 dòng, một dòng một file). Cột có sẵn:
  `duong_dan` (tính từ `Data/Data_Raw_n_Processing/`), `dinh_dang`, `kb`, `so_hieu_kho` (số hiệu kho cũ đăng ký, có thể
  sai hoặc trống), `url_kho`, `catalog_id` (đã chép vào `Data/DATA_v2/_inbox/<id>/`), `trung_voi` (trùng từng byte với
  file khác), `sha256`.
- Danh mục: `Data/DATA_v2/catalog.csv` (để biết văn bản nào đang cần).

## Lời giao việc

> Bạn đánh giá từng file raw trong kho văn bản pháp luật Việt Nam. Thư mục gốc: `<đường dẫn tuyệt đối tới Data>`.
>
> Mở `Data_Raw_n_Processing/danh_gia_raw.csv`. Với mỗi dòng, mở file ở `Data_Raw_n_Processing/<duong_dan>` và **chỉ
> đọc** (không sửa, không đổi tên, không xóa file nào). Điền 6 cột:
>
> | Cột | Giá trị |
> |---|---|
> | `van_ban_thuc_te` | Số hiệu và tên văn bản **đọc được trong nội dung file**, ví dụ `45/2019/QH14 Bộ luật Lao động`. Không chép từ `so_hieu_kho`. Không xác định được: `?` |
> | `loai_noi_dung` | `toan_van` (văn bản gốc đầy đủ), `hop_nhat` (văn bản hợp nhất VBHN), `bieu_mau` (mẫu đơn, phụ lục mẫu), `trich` (chỉ một phần), `tin_bai` (tin tức, bài phân tích, tóm tắt), `khac` |
> | `day_du` | `co` nếu có phần đầu (cơ quan ban hành, số hiệu, ngày) và phần cuối (điều khoản thi hành, chữ ký hoặc nơi nhận); `khong` nếu bị cắt; `?` nếu không mở được |
> | `chat_luong` | `tot`, `loi_font` (chữ Việt vỡ), `mat_bang` (bảng mất cấu trúc), `anh_scan` (PDF ảnh, không có lớp chữ), `rong`, `khong_mo_duoc` |
> | `ket_luan` | `dung` hoặc `bo` |
> | `ly_do` | Một câu ngắn. Bắt buộc khi `bo` hoặc khi `van_ban_thuc_te` khác `so_hieu_kho` |
>
> Luật kết luận:
> - `bo` nếu: `trung_voi` không trống (bản trùng); `tin_bai`; `rong`; `khong_mo_duoc`; `loi_font` nặng; hoặc là bản
>   kém hơn của cùng văn bản khi đã có bản tốt hơn (ưu tiên: PDF Công báo hoặc PDF có chữ ký > docx/doc chính thức > html > md).
>   Ghi rõ bản tốt hơn ở `ly_do`.
> - `zip`: liệt kê tên file bên trong ở `ly_do`, đánh giá theo file chính bên trong; không giải nén ra thư mục kho.
> - Văn bản đã hết hiệu lực hoặc bị thay thế **vẫn `dung`** nếu là toàn văn tốt: hệ thống cần bản cũ để trả lời câu hỏi
>   theo thời điểm.
> - `bieu_mau` thì `dung` nếu đọc được và biết thuộc văn bản nào (ghi văn bản gốc ở `van_ban_thuc_te`).
> - Không chắc thì để `ket_luan` trống và ghi lý do; người duyệt quyết.
>
> Ghi kết quả vào **chính file** `danh_gia_raw.csv`, giữ nguyên các cột và thứ tự dòng, UTF-8 BOM. Làm theo lô 50 dòng,
> lưu sau mỗi lô. Xong thì báo: số `dung`, số `bo`, số để trống, danh sách file `van_ban_thuc_te` khác `so_hieu_kho`.
> Không gọi mạng, không tải gì thêm.

## Sau khi Gemini xong (điều phối viên)

1. Kiểm mẫu: đọc lại 20 dòng ngẫu nhiên và mọi dòng để trống hoặc lệch số hiệu.
2. Đối chiếu file `dung` với danh mục đã duyệt: file thuộc văn bản có trong danh mục → chuyển vào thư mục nhận của văn
   bản đó; không thuộc danh mục → hỏi chủ dự án thêm vào danh mục hay bỏ.
3. Xóa file `bo`. Khi không còn file nào cần lấy, xóa cả `Data/Data_Raw_n_Processing/`.
