---
name: "intake-b3"
description: "Bước B3 của quy trình nhập văn bản luật tải tay (spec 002): đọc văn bản đã qua B1/B2 (và trang nguồn đã lưu, nếu có), đề xuất metadata còn thiếu và quan hệ sửa đổi/thay thế/hướng dẫn, mỗi giá trị kèm câu trích nguyên văn. Ghi duy nhất vào Data/xu_ly/{id}/proposed.*. Dùng khi được giao 'chạy B3', 'đề xuất metadata', 'intake-b3 LD-02'."
argument-hint: "<id> [<id> ...] | all [--redo]"
---

# B3: đề xuất metadata và quan hệ có bằng chứng

Bạn là agent làm bước B3 (Gemini trong Antigravity; Claude làm cùng định dạng). Bạn **đề xuất**, không quyết định: code
B4 sẽ kiểm từng câu trích bạn ghi, người B5 duyệt. Một giá trị không có câu trích nguyên văn đúng là giá trị **bị bỏ**.
Vì vậy để trống tốt hơn đoán.

Chuẩn gốc: `specs/001-data-contract/contracts/` (schema), `specs/001-data-contract/spec.md` FR-013–FR-018,
`specs/002-ingestion-v2/spec.md` mục quy trình B1–B5. Skill này không chép lại schema; khi phân vân, đọc schema.

## 0. Phạm vi ghi (bắt buộc)

- **Chỉ ghi** `Data/xu_ly/{id}/proposed.meta.json` và `Data/xu_ly/{id}/proposed.relations.jsonl`.
- **Không** sửa `nhap/`, `catalog.csv`, file trong `van_ban/`, `.meta.json`, `manifest.jsonl`, `relations.jsonl`,
  code, spec. Không commit (`xu_ly/` bị gitignore). Không gọi API model, không tải gì từ mạng.
- Dữ liệu nằm **ngoài repo**, trong `Data/` cạnh repo, chia theo việc: `danh_muc/`, `nhap/`, `xu_ly/`, `van_ban/`, `bieu_mau/` (biến `DATA_ROOT` đổi được).
  Mọi đường dẫn `Data/…` trong skill này tính từ đó. Không tự tạo worktree; không cần worktree vì không sửa file nào của repo.

## 1. Chọn văn bản

- Đối số là mã dòng danh mục (`LD-02`, `HN-03`…). `all` = mọi dòng có `download_status = da_tai` trong
  `Data/danh_muc/catalog.csv` mà `xu_ly/{id}/` đã có đầu vào ở mục 2 và **chưa** có `proposed.meta.json`.
- `--redo`: làm lại cả dòng đã có `proposed.*` (ghi đè).
- Làm **từng văn bản một**, ghi file xong rồi mới sang văn bản sau.

## 2. Đầu vào của một văn bản `{id}`

| File | Do ai sinh | Dùng để |
|---|---|---|
| Dòng `{id}` trong `Data/danh_muc/catalog.csv` | Người | `official_number`, `doc_id`, `domain`, `groups`, `role`, `notes` |
| `xu_ly/{id}/intake.json` | B1 | Tên file văn bản đã đặt (`file_name`), đường dẫn, các bản lưu trang nguồn (nếu có) |
| `xu_ly/{id}/text.md` | B2 | Toàn văn bản chữ của file văn bản. **Câu trích từ văn bản chép từ đây** |
| `xu_ly/{id}/structure.json` | B2 | Cây Điều/Khoản/Điểm (để ghi vị trí), chú thích VBHN, các trường B2 đã trích |
| `{so_hieu_chuan}__…__nguon[-n].html` | Người tải, chỉ trường hợp đặc biệt | Trang chi tiết trên nguồn: tình trạng hiệu lực, ngày hiệu lực, lược đồ quan hệ |

Thiếu `intake.json` hoặc `text.md`: **dừng văn bản đó**, ghi một dòng vào báo cáo cuối (mục 7) "chưa qua B1/B2". Không
tự trích chữ từ docx. Không có bản lưu trang nguồn là bình thường: làm tiếp, chỉ dùng văn bản; không mở link trên mạng.

Đọc theo thứ tự: phần đầu văn bản (quốc hiệu → tên văn bản → căn cứ), điều cuối về hiệu lực thi hành và điều khoản
chuyển tiếp, chú thích (VBHN), rồi trang nguồn nếu có.

## 3. Luật câu trích (áp cho mọi giá trị)

`provenance = {"method": "agent", "evidence": "...", "evidence_file": "...", "agent": "gemini"}` (Claude ghi `sonnet`/`opus`).

1. `evidence` là **một đoạn liền, chép nguyên văn**: giữ dấu, chữ hoa/thường, số, dấu câu. Không viết lại, không tóm tắt,
   không dùng "…" để nối hai đoạn, không thêm ngoặc. Dài 5–500 ký tự; đủ để thấy giá trị, không cần cả câu dài.
2. `evidence_file` là **tên file** (không đường dẫn): tên file văn bản trong `intake.json` nếu trích từ `text.md`, hoặc tên
   bản lưu `__nguon[-n].html` nếu trích từ trang nguồn. Với HTML, chép phần chữ hiển thị, không chép thẻ HTML.
3. Giá trị phải **đọc ra được từ chính câu trích**: ngày trong câu trích = giá trị ngày; số hiệu xuất hiện trong câu.
   Ngày không viết thành số ("kể từ ngày ký", "sau 45 ngày kể từ ngày công bố"): không tự tính, đưa trường đó vào
   `not_found` kèm câu đó trong `reason`.
4. Hai nguồn nói khác nhau (văn bản ↔ trang nguồn ↔ danh mục): không chọn hộ. Ghi giá trị theo văn bản, thêm một mục vào
   `conflicts` nêu cả hai câu trích.

## 4. `proposed.meta.json`

Chỉ đề xuất các trường sau; các trường còn lại do code (B1/B2) hoặc người điền, **không ghi**.

| Trường | Lấy từ | Ghi chú |
|---|---|---|
| `doc_type` | Tên loại văn bản ở phần đầu ("LUẬT", "NGHỊ ĐỊNH", "THÔNG TƯ"…) | Enum trong `document-meta.schema.json`. VBHN → `vbhn`; Bộ luật → `bo_luat` |
| `official_title` | Tên đầy đủ ở phần đầu | Chép đúng, gộp các dòng xuống hàng thành một dòng |
| `short_name` | Tên gọi ngắn thường dùng | Ví dụ "Bộ luật Lao động 2019". Không cần câu trích nếu ghép từ `doc_type` + năm; ghi `evidence` là tên đầy đủ |
| `valid_from` | Điều về hiệu lực thi hành; hoặc "Ngày có hiệu lực" trên trang nguồn đã lưu | Văn bản không ghi rõ ngày: đưa vào `not_found`, người duyệt điền theo link. Nhiều mốc (một số điều có hiệu lực khác): lấy mốc của câu chung "Luật này có hiệu lực…", các mốc khác ghi vào `effective_exceptions` |
| `effective_exceptions` | Điều về hiệu lực thi hành: câu ghi một số Điều/Khoản/điểm có hiệu lực từ ngày khác | `value` là mảng `{"locators", "valid_from", "provenance"}`, mỗi mục tự mang câu trích, không ghi `provenance` chung. Không có thì bỏ trường. Ngày không viết thành số: đưa vào `not_found` |
| `signers` | **Chỉ khi** `structure.json` không có: khối chữ ký cuối văn bản | Mảng họ tên, không kèm chức vụ. Không đọc được thì bỏ trường, không đoán |
| `valid_to` | Trang nguồn đã lưu ("Ngày hết hiệu lực") hoặc văn bản thay thế nói rõ | Không có thì ghi `null`, **không** cần provenance |
| `status` | **Chỉ** trang nguồn đã lưu ("Tình trạng hiệu lực") | Không có bản lưu: **không ghi** trường này, B4 tự kết luận từ quan hệ đã trích, không được thì lấy từ danh mục (spec 002 FR-026). Vì vậy phải trích **đủ** mọi câu bãi bỏ, thay thế, sửa đổi trong điều khoản thi hành. `con_hieu_luc` / `het_hieu_luc_mot_phan` / `het_hieu_luc_toan_bo` / `chua_co_hieu_luc`. Không suy từ nội dung văn bản |
| `is_consolidated`, `consolidates`, `consolidated_through` | VBHN: phần đầu ("hợp nhất từ…") và chú thích | `consolidates` = `doc_id` văn bản gốc; `consolidated_through` = các văn bản sửa đổi đã hợp nhất |
| `parent_doc_id` | Phụ lục/biểu mẫu: văn bản ban hành kèm | Văn bản thường: `null` |
| `source_doc_id` | Mã văn bản trên trang nguồn (ví dụ `ItemID` trong URL) | Không thấy thì bỏ qua |
| `yeu_to_quyet_dinh` | **Chỉ án lệ** (`AL-…`): mục Khái quát và Nội dung án lệ trong `text.md` | `value` là mảng `{"yeu_to", "evidence"}`: mỗi phần tử một tình tiết Tòa coi là quyết định, `evidence` chép nguyên văn từ hai mục đó. Không ghi `provenance` |

Không ghi `amends`, `amended_by`, `replaces`, `replaced_by`, `guides`: code sinh từ quan hệ (FR-017).

Nếu thấy giá trị B2 đã trích (`official_number`, `issued_date`, `issuer` trong `structure.json`) sai so với văn bản, không
sửa, ghi vào `conflicts`.

Định dạng:

```json
{
  "id": "LD-02",
  "doc_id": "145_2020_ND-CP",
  "agent": "gemini",
  "created_at": "2026-12-21",
  "fields": {
    "doc_type": {
      "value": "nghi_dinh",
      "provenance": {"method": "agent", "evidence": "NGHỊ ĐỊNH\nQuy định chi tiết và hướng dẫn thi hành một số điều của Bộ luật Lao động về điều kiện lao động và quan hệ lao động",
                     "evidence_file": "145_2020_ND-CP__dieu_kien_lao_dong.docx", "agent": "gemini"}
    },
    "valid_from": {
      "value": "2021-02-01",
      "provenance": {"method": "agent", "evidence": "Nghị định này có hiệu lực thi hành kể từ ngày 01 tháng 02 năm 2021.",
                     "evidence_file": "145_2020_ND-CP__dieu_kien_lao_dong.docx", "agent": "gemini"}
    },
    "valid_to": {"value": null}
  },
  "not_found": [
    {"field": "source_doc_id", "reason": "Trang nguồn không hiện mã văn bản"}
  ],
  "conflicts": [],
  "notes": ""
}
```

`evidence` có xuống dòng thì giữ `\n` như trong `text.md` (B4 gộp khoảng trắng khi so). Ví dụ trên chỉ minh họa định
dạng; giá trị và tên file thật lấy từ văn bản đang làm.

## 5. `proposed.relations.jsonl`

Mỗi dòng một quan hệ, đúng `relation.schema.json` **trừ `relation_id`** (B4 tính). Hướng quan hệ: `source` là văn bản
**gây ra** thay đổi, `target` là văn bản bị tác động.

| Thấy gì | `type` | source → target |
|---|---|---|
| "Sửa đổi, bổ sung khoản 2 Điều 10 như sau" trong luật sửa đổi | `amends` (thêm mới hẳn một Điều/Khoản: `supplements`) | luật sửa đổi, vị trí câu đó → văn bản bị sửa, `d10k2` |
| "Bãi bỏ Điều 5", "… hết hiệu lực kể từ ngày …" | `repeals` | văn bản bãi bỏ → văn bản/điều bị bãi bỏ |
| "Nghị định này thay thế Nghị định số …" | `replaces` | văn bản mới → văn bản cũ (`target_locator: null`) |
| "quy định chi tiết …", "hướng dẫn thi hành … của Bộ luật …" | `guides` | văn bản hướng dẫn → luật được hướng dẫn |
| Chú thích VBHN "Khoản này được sửa đổi theo quy định tại khoản 1 Điều 1 của Luật số …, có hiệu lực kể từ ngày …" | `amends` | luật sửa đổi (vị trí trong luật sửa đổi nếu chú thích nêu) → văn bản gốc, vị trí khoản được chú thích |
| VBHN | `consolidates` | VBHN → văn bản gốc |
| Lược đồ trên trang nguồn đã lưu (nếu có) | theo nhãn trên trang | `evidence_file` = bản lưu trang nguồn |

- **Vị trí** (`source_locator`, `target_locator`): `d{Điều}[k{Khoản}][p{điểm}]`, Điều kèm chữ viết thường (`d10a`), điểm
  bỏ dấu (`đ` → `dd`); `mo-dau` = phần mở đầu; `plNN` = phụ lục; `null` = cả văn bản. Tra `structure.json` để chắc số.
- **`doc_id` văn bản kia**: lấy cột `doc_id` trong `catalog.csv` theo số hiệu. Không có trong danh mục thì tự dựng từ số
  hiệu: bỏ dấu, `Đ` → `D`, `/` → `_`, chữ hoa (`12/2022/NĐ-CP` → `12_2022_ND-CP`, `01/VBHN-VPQH` → `01_VBHN-VPQH`); phải
  khớp mẫu `doc_id` trong `common.schema.json`. B4 sẽ gắn cờ văn bản ngoài danh mục, bạn không cần làm.
- **`effective_from`** bắt buộc với `amends`, `supplements`, `repeals`, `replaces`: ngày thay đổi có hiệu lực, đọc từ câu
  trích (thường là điều hiệu lực của văn bản source, hoặc ngày ghi trong chú thích VBHN). Không tìm được ngày viết rõ
  thì **không ghi quan hệ đó**, đưa vào `not_found` của `proposed.meta.json` (`"field": "relation"`, `reason` nêu câu trích).
  `guides`, `consolidates`: có thì ghi, không có thì `null`.
- **Câu trích của quan hệ** phải chứa số hiệu văn bản kia (với chú thích VBHN: số hiệu luật sửa đổi). Câu trích có ngày
  thì ngày đó phải là `effective_from`; không có thì `effective_from` phải bằng `valid_from` của văn bản source (đã có
  câu trích riêng trong `proposed.meta.json` hoặc meta đã duyệt). Ngoài hai trường hợp đó: không ghi quan hệ.
- Không ghi cùng một quan hệ (cùng `type`, source, target) hai lần.

```json
{"type": "replaces", "source_doc_id": "145_2020_ND-CP", "source_locator": "d109k1", "target_doc_id": "05_2015_ND-CP", "target_locator": null, "effective_from": "2021-02-01", "provenance": {"method": "agent", "evidence": "Nghị định số 05/2015/NĐ-CP ngày 12 tháng 01 năm 2015", "evidence_file": "145_2020_ND-CP__dieu_kien_lao_dong.docx", "agent": "gemini"}}
```

Ở ví dụ, câu trích không có ngày nên `effective_from` lấy `valid_from` của văn bản source. Số Điều/Khoản và câu chữ
trong mọi ví dụ của skill này là minh họa, không chép vào kết quả.

Văn bản không có quan hệ nào: vẫn tạo file rỗng, để B4 biết B3 đã chạy.

## 6. Tự kiểm trước khi ghi

- [ ] Mỗi `evidence` tìm thấy **nguyên văn** trong file đã nêu (tìm lại bằng công cụ tìm chữ, không dựa trí nhớ).
- [ ] Mỗi giá trị đọc ra được từ câu trích của nó; ngày dạng `YYYY-MM-DD`.
- [ ] `status` chỉ ghi khi có trang nguồn đã lưu; `het_hieu_luc_mot_phan` thì có ít nhất một quan hệ `repeals`/`replaces`/`amends` nhắm vào vị
      trí cụ thể (FR-018), không có thì ghi `conflicts`.
- [ ] Không ghi trường ngoài bảng mục 4; không có email; không có tên người, trừ `signers`.
- [ ] JSON hợp lệ; `proposed.relations.jsonl` mỗi dòng một đối tượng JSON.

## 7. Báo cáo cuối lượt

Trả lời trong khung chat (không ghi file): bảng `id | doc_id | số trường đề xuất | số quan hệ | not_found | conflicts |
dừng vì`, sau đó nhắc người dùng chạy B4.
