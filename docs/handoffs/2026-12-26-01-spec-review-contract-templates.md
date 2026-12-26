---
id: 2026-12-26-01
prev: 2026-12-25-02-embedding-compare.md
phien: kien-truc
branch: ide/fix-spec-parser-ld (worktree .worktrees/fix-spec-parser-ld)
spec: 001, 002, 003, 004, 007, 009, 011, 012
commits: 0841968..commit chứa handoff này. PR vào main mở ngay sau commit này
author: Claude Code (Opus)
---

# Handoff 2026-12-26-01: rà spec, mẫu hợp đồng tham khảo, tách spec truy xuất, ghép main

## 1. Mục tiêu phiên
Rà lại spec 001, 002 và các spec liên quan trước khi code tiếp; chốt cách soạn hợp đồng và dùng mẫu của bên thứ ba; đưa nhánh về trạng thái
mở được PR.

## 2. Đã làm
- **Hiệu lực và truy xuất:** hết hiệu lực toàn bộ phải có `valid_to` (`0841968`); so vị trí giao nhau khi chọn giữa VBHN, văn bản gốc và văn
  bản sửa đổi (`acae4bb`); nêu rõ chỗ kho thiếu văn bản (`0a44d6f`); thẻ `contract_types` gắn cả VBHN (`199a0d5`); `parent_chunk_id` là mã
  đơn vị cha (`eaa3724`); `citation_links` lấy từ `cross_refs` (`898cbba`); lọc lĩnh vực mềm và đo hybrid theo #98 (`3560d04`).
- **Văn bản scan:** spec 009 nhận văn bản quy phạm dạng scan, đối chiếu hai model (`b07f43d`, `6e1e384`).
- **Hợp đồng:** mức độ bắt buộc của từng quy định (`f9abfa3`, `866072e`); chỉ báo "thiếu" với nội dung luật bắt buộc (`c5a0810`); soạn theo
  hồ sơ loại hợp đồng (`4ea0723`).
- **Mẫu tham khảo:** constitution 1.3.0 thêm ngoại lệ cho kho mẫu (`a683302`); spec 011 FR-010, FR-011: luôn kèm cảnh báo, code chặn không
  cho LLM nhận (`ef88c41`).
- **Tách spec 002:** phần lập chỉ mục và truy xuất thành spec 012, giữ nguyên số FR, SC, T, R (`78ffe06`).
- **Ghép `main`** (`6d16216`): hai file xung đột, `STATE.md` và `specs/002-ingestion-v2/tasks.md`; cách xử lý từng khối ghi trong commit.
- **Issue:** mở #105, #106, #107 cho phần code biểu mẫu lệch spec 011. Chưa sửa code.

## 3. Kiểm tra và số đo
| Lệnh / việc kiểm | Kết quả | File kết quả |
|---|---|---|
| `python -B -m unittest`, đủ 39 module của `be/tests`, cài như CI, chia năm phần, trên cây `6d16216` | 455 test, OK, bỏ qua 2 | — |
| Tham chiếu FR, T, R, mục giữa spec 002 và 012 | Không mã trùng, không tham chiếu hỏng | — |
| Mẫu tham khảo có vào prompt khi hỏi tiếp không (LLM giả, offline) | 8/9 mẫu có dòng nguyên văn trong prompt | #106 |
| Nhãn `source_kind` | 63/72 mẫu trong catalog và 212/212 dòng dựng `legal_forms` không có nhãn, đang ghi là `official` | #105 |

Trên Windows, `tests.test_legal_sources` (từ `main`) lỗi `UnicodeEncodeError` ở một test nếu không đặt `PYTHONUTF8=1`, vì
`be/intake/resolve_links.py` in tiếng Việt ra console cp1252. CI Linux không gặp. Chưa mở issue.

Chưa chạy: SC-003, SC-004, SC-007 (cần index trên VM); test cần Qdrant, GPU.

## 4. Rà soát issue
| ID | Hành động | Ghi chú |
|---|---|---|
| #105, #106, #107 | opened | Code biểu mẫu lệch spec 011 FR-010, FR-011; phải xong trước khi bật `FORMS_ENABLED` |
| #98 | scheduled → specs/012 T061, T036; specs/003 FR-009 | Quyết định đã ghi vào spec 012 FR-011, research R22. Chưa bình luận vào issue |
| #93 | scheduled → specs/012 T027, T035 | FR-004, research R13; hàm so vị trí giao nhau ở specs/002 T025. Chưa bình luận vào issue |
| #11 | touched | Constitution 1.3.0 và spec 011 cho giữ mẫu tham khảo nếu có nhãn, nguồn, cảnh báo; còn thiếu người rà |
| #22 | touched | Spec 009 đã có cách đọc văn bản quy phạm dạng scan; còn chọn model |
| #38 | touched | Spec 002, 007 có mức độ `bat_buoc`, `nen_co`; chưa có dữ liệu |
| #95, #97 | carried (Giữ 1) | Ghi ở spec 012 mục "Chưa quyết", chờ chủ dự án chốt |
| #1, #10, #96 | carried (Giữ 1) | Chưa văn bản nào qua đủ B1–B5; #96 chờ T018 |
| #92, #101, #102, #103 | carried (Giữ 1) | Việc của phiên khác; #92 đợi B4, B5 dùng cấu hình chung |
| #5, #9, #84, #87, #88 | carried (Giữ 2) | Không đụng tới; #87 chờ chủ dự án chốt |
| #14, #15, #16, #19, #20, #23, #24, #25, #27, #28, #29, #32, #35, #36, #37, #39, #68 | quá hạn | Chờ chủ dự án duyệt đề xuất ở handoff 2026-12-24-01 mục 4 |

## 5. Quyết định mới (chủ dự án, 26/12)
- Được dùng mẫu hợp đồng của bên không thuộc nhà nước, chỉ để người dùng tham khảo: bắt buộc cảnh báo, và phải có cơ chế để LLM không lấy hay
  dựa vào mẫu đó khi sinh.
- Bản nháp hợp đồng luôn kèm cảnh báo và luôn cần luật sư hoặc người có chuyên môn duyệt.
- Tách spec 002: phần truy xuất thành spec 012.
- Đồng ý mở PR cho nhánh này. Mọi spec vẫn `Draft`; chỉ chủ dự án đổi `Status`.

## 6. Việc tiếp theo
1. Chủ dự án xem và merge PR; đọc spec 001, 002, 011, 012 rồi đổi `Status` nếu duyệt.
2. Phiên `parser`: T025 (áp ngày hiệu lực theo từng vị trí, hàm so vị trí giao nhau) — bắt đầu từ `specs/002-ingestion-v2/research.md` R12, R14.
3. Chốt #97 và #95 trước khi làm truy xuất — bắt đầu từ `specs/012-retrieval-v2/spec.md` mục "Chưa quyết".

## 7. Phiên sau cần biết
- Đổi mặc định `source_kind` thành `reference` trước khi gắn nhãn thì mọi mẫu nhà nước cũng thành mẫu tham khảo. Thứ tự làm ghi ở #105.
- Các commit `ff4a8f5`..`236a704` (chiều 25/12, phiên `parser`: T007, T011, T012, T033 và ba commit spec) chưa có handoff riêng. Khối `parser` trong
  `STATE.md` vẫn ghi T012, T033 đang dở, trong khi `tasks.md` đã để `review`; phiên `parser` cập nhật khi quay lại.
- PR #104 (handoff của phiên `crawl`) cũng sửa `STATE.md`. PR nào merge sau phải ghép lại: mỗi khối lấy bản của phiên đó, rồi chạy
  `status.py --write`.
- Skill và script ở `.Agent/` trên nhánh này là bản của `main` sau PR #100.
