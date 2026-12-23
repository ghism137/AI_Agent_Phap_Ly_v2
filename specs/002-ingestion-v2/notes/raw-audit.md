# T044: Đánh giá file raw trong kho Data_Raw_n_Processing

Giao cho: Gemini Flash trên Antigravity (đọc và phân loại, không cần model mạnh).
Dán nguyên văn mục "Lời giao việc" vào Antigravity, thay `<DATA>` bằng đường dẫn tuyệt đối tới thư mục `Data/` cạnh repo.

## Vì sao

`Data/Data_Raw_n_Processing/data/raw/` có 375 file luật lao động và văn bản liên quan, tải trong đợt trước (357 file)
cộng 18 docx ở `raw/Lao_Dong/`. Nguồn, người tải và thời điểm tải không được ghi đủ: chủ dự án quyết định coi tất cả là
do chủ dự án tải (mã `m1`) và không truy thêm. Việc còn lại: biết mỗi file là văn bản nào và còn **dùng** được không.
File dùng được chuyển vào `Data/nhap/quy_pham/`; file bỏ bị xóa; xong thì xóa cả `Data_Raw_n_Processing/`.

## Đầu vào

- Bảng `<DATA>/Data_Raw_n_Processing/danh_gia_raw.csv` (UTF-8 BOM, 375 dòng, một dòng một file). Cột có sẵn:
  `duong_dan` (tính từ `Data_Raw_n_Processing/`), `dinh_dang`, `kb`, `so_hieu_kho` (số hiệu đợt trước gán, có thể sai
  hoặc trống), `url_kho`, `catalog_id` (dòng danh mục mà file có vẻ thuộc về), `trung_voi` (trùng từng byte với file
  khác), `sha256`.
- Danh mục văn bản cần có: `<DATA>/danh_muc/catalog.csv`.

## Lời giao việc

> Bạn đánh giá từng file trong một kho văn bản pháp luật Việt Nam. Thư mục gốc: `<DATA>`.
>
> Mở `Data_Raw_n_Processing/danh_gia_raw.csv`. Với mỗi dòng, mở file `Data_Raw_n_Processing/<duong_dan>` và **chỉ
> đọc** (không sửa, đổi tên, xóa hay di chuyển file nào). Trước hết xác định file là **văn bản nào**, rồi điền 8 cột:
>
> | Cột | Giá trị |
> |---|---|
> | `van_ban_thuc_te` | Số hiệu và tên văn bản **đọc được trong nội dung file**, ví dụ `45/2019/QH14 Bộ luật Lao động`. Không chép từ `so_hieu_kho`. Biểu mẫu, phụ lục: ghi văn bản ban hành nó. Không xác định được: `?` |
> | `loai_noi_dung` | `toan_van` (văn bản gốc đầy đủ), `hop_nhat` (văn bản hợp nhất, VBHN), `bieu_mau` (mẫu, phụ lục mẫu), `trich` (chỉ một phần), `tin_bai` (tin tức, bài phân tích, tóm tắt), `khac` |
> | `hieu_luc` | Tình trạng **hôm nay**: `con` (còn hiệu lực, kể cả đã được sửa đổi một phần), `het` (hết hiệu lực toàn bộ), `het_mot_phan` (một số điều hết hiệu lực), `chua` (chưa có hiệu lực), `?` |
> | `thay_the_boi` | Số hiệu văn bản thay thế hoặc bãi bỏ nó, nếu `hieu_luc = het`; bản hợp nhất cũ: số hiệu bản hợp nhất mới hơn |
> | `day_du` | `co` nếu có phần đầu (cơ quan ban hành, số hiệu, ngày) và phần cuối (điều khoản thi hành, chữ ký hoặc nơi nhận); `khong` nếu bị cắt; `?` nếu không mở được |
> | `chat_luong` | `tot`, `loi_font` (chữ Việt vỡ), `mat_bang` (bảng mất cấu trúc), `anh_scan` (PDF ảnh, không có lớp chữ), `rong`, `khong_mo_duoc` |
> | `ket_luan` | `dung` hoặc `bo` |
> | `ly_do` | Một câu ngắn. Bắt buộc khi `bo`, khi để trống `ket_luan`, hoặc khi `van_ban_thuc_te` khác `so_hieu_kho` |
>
> Kiểm hiệu lực: dùng hiểu biết của bạn và tra trên vbpl.vn hoặc thuvienphapluat.vn (mục "Tình trạng hiệu lực", "Văn
> bản thay thế"). Chỉ được đọc web, không tải file nào về.
>
> Luật kết luận `bo` (ghi lý do tương ứng):
> 1. **Lỗi thời**: `hieu_luc = het`, hoặc là bản hợp nhất đã có bản hợp nhất mới hơn.
> 2. **Trùng**: `trung_voi` không trống; hoặc là bản kém hơn của cùng văn bản khi đã có bản tốt hơn trong kho. Thứ tự
>    ưu tiên: PDF Công báo hoặc PDF có chữ ký > docx/doc > html > md. Ghi đường dẫn bản tốt hơn ở `ly_do`.
> 3. **Không phải văn bản**: `tin_bai`, `khac`.
> 4. **Chất lượng không đảm bảo**: `rong`, `khong_mo_duoc`, `anh_scan`, `loi_font` nặng, `mat_bang` ở phần nội dung
>    chính, hoặc `day_du = khong` mà kho không có bản đầy đủ khác.
>
> Còn lại là `dung`; `het_mot_phan` vẫn `dung`. `zip`: liệt kê tên file bên trong ở `ly_do` và đánh giá theo file chính
> bên trong, không giải nén vào kho. Không chắc thì để `ket_luan` trống và ghi lý do; người duyệt quyết.
>
> Ghi kết quả vào **chính file** `danh_gia_raw.csv`, giữ nguyên các cột và thứ tự dòng, UTF-8 BOM. Làm theo lô 50 dòng,
> lưu sau mỗi lô. Xong thì báo: số `dung`, số `bo` theo từng lý do (1–4), số để trống, và danh sách dòng có
> `van_ban_thuc_te` khác `so_hieu_kho`.

## Sau khi Gemini xong (điều phối viên)

1. Kiểm mẫu: đọc lại 20 dòng ngẫu nhiên, mọi dòng để trống, mọi dòng lệch số hiệu, mọi dòng `bo` vì lỗi thời (đối chiếu
   `thay_the_boi` có trong danh mục chưa).
2. File `dung` thuộc văn bản có trong `danh_muc/catalog.csv` → chuyển vào `Data/nhap/quy_pham/`, cập nhật `source_url` nếu
   `url_kho` có, `assignee = m1`. Không thuộc danh mục → hỏi chủ dự án thêm vào danh mục hay bỏ.
3. Xóa file `bo`. Khi không còn file nào cần lấy, xóa cả `Data/Data_Raw_n_Processing/`.
