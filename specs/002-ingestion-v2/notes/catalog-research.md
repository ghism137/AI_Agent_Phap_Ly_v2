# T045: Tra cứu mở rộng danh mục văn bản cần tải

Giao cho: Gemini trên Antigravity, có tra web. Nên chạy 4 phiên song song, mỗi phiên một lĩnh vực (mục "Phạm vi").
Dán nguyên văn "Lời giao việc", thay `<DATA>` bằng đường dẫn tuyệt đối tới `Data/` và `<LINH_VUC>` bằng một dòng của
bảng phạm vi.

## Vì sao

`Data/danh_muc/catalog.csv` có 56 dòng (khoảng 70 văn bản) cho ba luật chính và văn bản dùng chung: quá ít. Thiếu nhiều
văn bản hướng dẫn, văn bản sửa đổi, văn bản hợp nhất, án lệ, biểu mẫu chính thức và luật hỗ trợ. Mục tiêu sau mở rộng:
khoảng 130–180 văn bản, **chỉ văn bản còn hiệu lực** (kể cả hết hiệu lực một phần); văn bản đã bị thay thế không đưa vào.
Kết quả là **đề xuất**: chủ dự án duyệt rồi mới gộp vào `catalog.csv` và file 4.

## Phạm vi

| Mã | Lĩnh vực | Gồm |
|---|---|---|
| LD | Lao động | Bộ luật Lao động và văn bản hướng dẫn; tiền lương, lương tối thiểu; BHXH, BHYT, BHTN; an toàn, vệ sinh lao động; việc làm; công đoàn; người lao động nước ngoài, đi làm việc ở nước ngoài; xử phạt vi phạm hành chính về lao động |
| HN | Hôn nhân và gia đình | Luật HNGĐ và hướng dẫn (kể cả nghị quyết HĐTP); hộ tịch; nuôi con nuôi; phòng, chống bạo lực gia đình; xác định cha mẹ con, mang thai hộ; xử phạt hành chính lĩnh vực này |
| DD | Đất đai | Luật Đất đai 2024 và các nghị định, thông tư hướng dẫn; nhà ở; kinh doanh bất động sản; công chứng; lệ phí trước bạ, thuế thu nhập từ chuyển nhượng; xử phạt hành chính về đất đai |
| CH | Dùng chung | Bộ luật Dân sự; Bộ luật Tố tụng dân sự; án phí, lệ phí Tòa án; án lệ liên quan ba lĩnh vực; biểu mẫu tố tụng dân sự; hòa giải, đối thoại tại Tòa án; hòa giải ở cơ sở; thi hành án dân sự; giao dịch điện tử; trợ giúp pháp lý; tố tụng hành chính khi khởi kiện quyết định về đất đai, lao động |

## Lời giao việc

> Bạn lập danh sách văn bản pháp luật Việt Nam **còn hiệu lực tại ngày 2026-12-21** cho lĩnh vực `<LINH_VUC>` (xem bảng
> phạm vi trong file `<repo>/specs/002-ingestion-v2/notes/catalog-research.md`). Danh sách dùng để tải văn bản cho một
> trợ lý pháp lý trả lời câu hỏi của người dân.
>
> 1. Đọc `<DATA>/danh_muc/catalog.csv` (danh mục hiện có). Không lặp lại văn bản đã có; nếu thấy dòng hiện có đã hết
>    hiệu lực hoặc sai số hiệu, ghi vào phần "Sửa dòng hiện có" của báo cáo.
> 2. Tìm văn bản theo 6 nhóm: (a) luật chính đang có hiệu lực; (b) nghị định, thông tư, nghị quyết HĐTP hướng dẫn;
>    (c) văn bản sửa đổi, bổ sung còn hiệu lực; (d) văn bản hợp nhất (VBHN) mới nhất của luật chính và nghị định chính;
>    (e) án lệ liên quan; (f) văn bản ban hành biểu mẫu chính thức.
> 3. **Mỗi văn bản phải có bằng chứng web**: một kết quả `search_web` có tiêu đề khớp văn bản (đúng số hiệu, đúng loại)
>    trên trang chính thống (vbpl.vn, chinhphu.vn, vanban.chinhphu.vn, congbao, quochoi.vn, toaan.gov.vn,
>    anle.toaan.gov.vn, trang bộ ngành .gov.vn; thuvienphapluat.vn, luatvietnam.vn khi không có trang chính thống). Tình
>    trạng hiệu lực lấy từ đoạn trích của kết quả đó. Ghi `source_url`, `nguon_tieu_de` (tiêu đề kết quả), `nguon_trich`
>    (đoạn trích về hiệu lực) để người khác kiểm lại (chủ dự án chốt 2026-12-21: chạy nền chỉ có `search_web`). Không
>    ghi văn bản không có kết quả khớp tiêu đề. Hiểu biết sẵn có của bạn có thể đã cũ: năm 2024–2026 có nhiều luật mới
>    và văn bản bị thay thế, luôn kiểm lại.
> 4. Xếp ưu tiên: `P0` luật chính và nghị định hướng dẫn chính; `P1` văn bản hướng dẫn hay dùng cho câu hỏi thường gặp;
>    `P2` văn bản hỗ trợ, thủ tục, xử phạt; `P3` có thì tốt.
>
> Ghi kết quả vào `<DATA>/danh_muc/de_xuat/de_xuat_<MA>.csv` (`<MA>` = LD, HN, DD, CH1 hoặc CH2), UTF-8 BOM, các cột:
>
> | Cột | Giá trị |
> |---|---|
> | `title` | Tên đầy đủ, ví dụ `Nghị định 145/2020/NĐ-CP quy định chi tiết và hướng dẫn thi hành một số điều của Bộ luật Lao động về điều kiện lao động và quan hệ lao động` |
> | `official_number` | Số hiệu chính xác, ví dụ `145/2020/NĐ-CP`; án lệ: `Án lệ số 52/2021/AL` |
> | `doc_type` | `luat`, `bo_luat`, `nghi_dinh`, `thong_tu`, `thong_tu_lien_tich`, `nghi_quyet`, `van_ban_hop_nhat`, `an_le`, `quyet_dinh` |
> | `issued_date`, `valid_from` | `YYYY-MM-DD`, đọc trên trang chính thống |
> | `status` | `con` hoặc `het_mot_phan` |
> | `role` | `goc`, `huong_dan`, `sua_doi`, `hop_nhat`, `an_le`, `bieu_mau`, `ho_tro` |
> | `relates_to` | Số hiệu văn bản mà nó hướng dẫn, sửa đổi hoặc hợp nhất (nhiều thì cách nhau bằng `;`) |
> | `priority` | `P0`–`P3` |
> | `source_url` | Link kết quả tìm kiếm khớp tiêu đề |
| `nguon_tieu_de`, `nguon_trich` | Tiêu đề và đoạn trích về hiệu lực của kết quả đó, chép nguyên |
| `kiem_lai` | Để trống; người kiểm điền |
> | `ly_do` | Một câu: văn bản này trả lời loại câu hỏi nào |
>
> Báo cáo cuối: số văn bản theo `priority` và `role`; phần "Sửa dòng hiện có"; danh sách văn bản bạn nghi cần nhưng
> không tìm được trang chính thống.

## Sau khi Gemini xong (điều phối viên)

1. Kiểm mẫu: mở 15 link ngẫu nhiên mỗi lĩnh vực; kiểm mọi văn bản P0 và mọi dòng "Sửa dòng hiện có".
2. Gộp 4 file, bỏ trùng, gán `id` tiếp theo (`LD-22`…), `domain`, `groups`, sinh `doc_id`; trình chủ dự án duyệt.
3. Sau khi duyệt: ghi vào `Data/danh_muc/catalog.csv`, cập nhật file 4 mục 5–8 và các chỗ dẫn chiếu số lượng.
