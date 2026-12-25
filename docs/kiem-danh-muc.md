# Kiểm duyệt chéo danh mục văn bản

Các luật bắt buộc, rút từ lỗi đã gặp: `.Agent/rules/catalog-check.md`.

Dùng cho mọi mảng (`LD`, `HN`, `DD`, `CH`) của `Data/danh_muc/catalog.csv`. Bộ kiểm không sửa danh mục: nó ghi ra bảng duyệt, người
duyệt quyết, rồi mới sửa những dòng đã duyệt.

Hiệu lực xét tại 01/01/2027. Văn bản có hiệu lực muộn hơn trong năm 2027 vẫn được đưa vào và được dùng: `status` là nhãn để trợ lý
nói rõ quy định nào đang áp dụng, quy định nào sắp áp dụng, không phải lý do để loại văn bản. Chưa đủ căn cứ thì ghi `chua_xac_dinh`, không để
trống; bộ kiểm báo `chua_xac_minh` để người duyệt xem lại.

## Các lớp

1. **Máy** (`be/intake/check_catalog.py`): ô trống, sai mẫu, trùng dòng, các cột mâu thuẫn nhau.
2. **Tra mù**: hai lượt độc lập, **khác họ model**, không được thấy giá trị đang kiểm. Danh mục hiện tại do Claude làm, nên Claude chỉ
   được là một trong hai lượt, không bao giờ là lượt duy nhất; lượt kia dùng Gemini Hydrogen hoặc Helium (chủ dự án chốt 24/12/2026). File kết quả
   không ghi họ model nên bộ kiểm không tự chặn được: người chạy đặt tên file theo model và truyền đúng hai file. Văn bản thường chỉ đưa số hiệu; văn bản hợp
   nhất (VBHN) chỉ đưa tên và số văn bản gốc, giấu số VBHN đang ghi.
3. **Phán xử** (chỉ Claude Opus 5.5): trong phạm vi hẹp ở dưới, và chỉ đề xuất. Danh mục do Claude làm thì bỏ lớp này: ô lệch đi
   thẳng tới người duyệt.
4. **Người duyệt**: mở link, chốt mọi thay đổi và toàn bộ cột `status`.

## Nhãn của mỗi ô

| Nhãn | Nghĩa |
|---|---|
| `dung` | Mọi lượt tra khớp nhau, khớp danh mục, có ít nhất một nguồn chính thống; dòng P0, P1 cần đủ hai lượt, **mỗi lượt có nguồn chính thống riêng** |
| `lech` | Có hai giá trị khác nhau ở bất kỳ đâu: danh mục với nguồn, model với model, cột với cột |
| `cu` | Số hiệu có thật nhưng đã có VBHN mới hơn; bản mới gộp cả phần sắp áp dụng thì giữ cả hai bản, mỗi bản một dòng (`LD-23`, `LD-23b`) |
| `thieu` | Ô trống, hoặc title đòi VBHN mà chưa ghi số |
| `chua_xac_minh` | Không tìm thấy, chỉ có nguồn ngoài, link `http`, hoặc link chuyển hướng chưa giải. Không bao giờ tính là đúng |

Mọi nhãn khác `dung` đều vào bảng duyệt, kể cả khi Opus đã có đề xuất.

## Thế nào là lệch

So sau khi chuẩn hóa Unicode và khoảng trắng. Ngoài ra:

| So | Không lệch | Lệch | Opus được xử |
|---|---|---|---|
| Số hiệu | Trùng từng ký tự | Khác bất kỳ ký tự nào: số, năm, loại, cơ quan | Không |
| VBHN | Trùng số mới nhất và ngày ký | Có bản mới hơn; hai lượt ra hai bản; còn văn bản sửa đổi chưa gộp | Không |
| Tìm thấy | Mọi lượt đều thấy | Lượt thấy, lượt không | Không |
| Link | Trang văn bản hoặc file gốc, đúng số | Số trong link khác; bài giới thiệu; tên miền không chính thống | Không |
| Hiệu lực | Cùng tình trạng, có văn bản làm căn cứ | Khác tình trạng, hoặc không có căn cứ | Không |
| Ngày ký | Cùng ngày | Khác ngày | Có, khi nguồn chính thống ghi rõ một ngày là thông qua, một ngày là ký |
| Tên | Cùng nội dung, một bên rút gọn | Khác nội dung | Có, khi số và ngày đã khớp, chỉ khác cách viết |
| Chọn link | | Nhiều link chính thống đều đúng văn bản | Có: ưu tiên trang có file tải, rồi cổng cấp cao hơn |

Opus ghi đề xuất kèm lý do vào `opus_de_xuat`. Không đủ căn cứ thì để trống. Opus không đổi nhãn, không sửa danh mục, không dùng
trí nhớ thay cho nguồn.

## Đúng văn bản nhưng nguồn không chính thống

Chính thống: `*.gov.vn`, `chinhphu.vn`, `vbpl.vn`, `quochoi.vn` và các tên miền chủ dự án duyệt riêng, chỉ nhận `https`. Danh sách nằm ở
`be/config/legal_sources.json`, đọc qua `be/intake/legal_sources.py`; không chép ra chỗ khác. Mọi trang khác chỉ dùng để phát hiện.

1. Lấy số hiệu, tên, ngày từ trang ngoài làm từ khóa, tìm lại trên các tên miền chính thống: lần một theo số hiệu, lần hai theo
   tên và ngày ký.
2. Thấy trang chính thống: dùng link đó, bỏ link ngoài.
3. Vẫn không thấy: nhãn `chua_xac_minh`, `source_url` để trống. Link ngoài chỉ nằm ở cột `nguon` của bảng duyệt, không vào danh mục.
4. Hai model cùng dẫn trang ngoài vẫn là `chua_xac_minh`: các trang này thường chép của nhau.
5. Trang ngoài và trang chính thống ghi khác nhau: theo trang chính thống. Riêng trang ngoài nói có VBHN hoặc văn bản mới hơn thì phải
   báo, vì cổng nhà nước có thể đăng chậm.
6. Trang chính thống nhưng là bài giới thiệu: đủ để xác nhận số hiệu, không được dùng làm `source_url`.

Người duyệt có thể tự tìm trang chính thống, hoặc duyệt ngoại lệ cho riêng dòng đó và ghi lý do trong `notes`.

## Link chuyển hướng của Gemini

Gemini trả link `grounding-api-redirect`, không cho thấy trang thật. Tên miền model tự khai (`mien`) không phải bằng chứng. Chạy
`resolve_links` ngay sau lượt tra: script chỉ hỏi Google, không mở trang đích, và ghi địa chỉ thật vào `url_that`. Link hết hạn hoặc lỗi mạng
thì giữ nguyên và chưa được tính; chạy lại lệnh để thử tiếp.

## Chạy

```bash
cd be
python -m intake.resolve_links <luot1>.json                               # chỉ khi lượt đó do Gemini tra
python -m intake.check_catalog --mang HN                                  # lớp 1
python -m intake.check_catalog --mang HN --tra <luot1>.json <luot2>.json  # thêm lớp 2
```

Kết quả: `Data/xu_ly/kiem_duyet/<mảng>.csv`. Người duyệt điền cột `quyet_dinh`. Chạy lại sẽ ghi đè file, nên lưu bản đã duyệt
sang tên khác trước khi chạy lại.

Script tự nhận hai dạng kết quả tra: văn bản thường (`so_hieu_nguon`, `ten`, `ngay_ky`, `nguon`) và VBHN (`vbhn`, `moi_nhat`,
`con_sua_doi_chua_gop`). Mẫu trường xem trong `be/tests/test_check_catalog.py`.
