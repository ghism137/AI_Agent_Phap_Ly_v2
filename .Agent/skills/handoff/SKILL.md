---
name: "handoff"
description: "Write the end-of-session handoff for tro-ly-luat-dan-su: review every open issue (GitHub Issues, plus legacy rows in docs/issues.md) (close, schedule into a spec task, carry with reason, or accept), write a linked handoff in docs/handoffs/, and update this session's own block in STATE.md. Use at the end of a work session, before switching agent/tool, or when asked to 'handoff', 'bàn giao', 'cập nhật state'. With argument 'check': only audit the chain and the issue register, change nothing."
argument-hint: "[check] | [tiêu đề ngắn của phiên]"
---

# Handoff (bàn giao cuối phiên)

Ba nơi, ba vai trò. Không trộn:

| File | Vai trò | Cách ghi |
|---|---|---|
| `docs/handoffs/YYYY-MM-DD-NN-slug.md` | Nhật ký: phiên này đã làm gì | Tạo mới mỗi phiên; **không sửa handoff cũ** |
| **GitHub Issues** (`ghism137/tro-ly-luat-dan-su`) | Sổ vấn đề và nợ kỹ thuật (nơi chính) | `gh issue create/comment/close/edit` |
| `docs/issues.md` | Bảng đổi mã `ISS-NNN → #N`; issue cũ **chưa** chuyển lên GitHub | Sửa tại chỗ cho dòng chưa chuyển; khi chuyển thì xóa dòng, thêm vào bảng đổi mã |
| `STATE.md` | Ảnh chụp hiện tại: phần chung và một khối cho mỗi phiên, chi tiết bằng link | Chỉ sửa khối của phiên mình; khối số liệu do `status.py` sinh |

Vấn đề và nợ **không bao giờ** chỉ nằm trong văn bản handoff: phải là một issue GitHub (`#N`) hoặc, nếu chưa chuyển,
một dòng `ISS-NNN` trong `docs/issues.md`. Vấn đề **mới** luôn tạo trên GitHub, không thêm `ISS-NNN` mới.

**Giữ** của issue GitHub không lưu ở đâu cả: tính từ các handoff, bằng số handoff liên tiếp gần nhất (khác ngày nhau)
ghi `carried` cho `#N` ở mục 4. Repo public: không ghi dữ liệu cá nhân, secret, đường dẫn máy cá nhân vào issue.

## Chế độ `check` (chỉ đọc)

Báo cáo, không sửa file:
1. Chuỗi: mỗi handoff có `prev:` trỏ tới file đang tồn tại; chỉ có một gốc (`prev: (gốc chuỗi)`). Hai phiên song song có thể
   cùng trỏ về một handoff: chuỗi tách nhánh, không phải lỗi.
2. Mỗi khối phiên trong `STATE.md` trỏ tới handoff mới nhất có `phien:` là mã của phiên đó.
3. Issue `open` có `Giữ` ≥ 3 → **quá hạn**, phải xử lý ở phiên này. Issue GitHub quá hạn mà chưa có label `stale`;
   issue có `stale` nhưng đã có tiến triển.
4. Issue `scheduled` trỏ tới task không còn trong `specs/NNN-*/tasks.md`, hoặc task đó đã `[X]` mà issue chưa đóng.
5. Issue có cột `Mở ở` trỏ tới handoff không tồn tại.

## Chế độ viết (mặc định)

### Bước 1: thu thập (không đoán)
- `git status`, `git log --oneline` từ commit ghi trong handoff trước; `python .Agent/scripts/status.py` (mục, worktree,
  job, agent, PR, CI, cảnh báo). Mọi dòng Cảnh báo phải được xử lý hoặc ghi thành issue ở bước 2.
- Xác định mã phiên của mình (bảng "Các phiên" trong `STATE.md`; chưa rõ thì hỏi chủ dự án). Đọc khối của phiên mình, handoff
  mới nhất của phiên mình, `docs/issues.md`.
- `gh issue list --repo ghism137/tro-ly-luat-dan-su --state open --limit 200 --json number,title,labels`; issue đóng
  từ handoff trước: `gh issue list --state closed --search "closed:>=YYYY-MM-DD"`.
- Nếu có nhánh `ais/*` mới: ghi vào STATE.md mục "Nhánh ais chờ xử lý" (xem `.Agent/rules/branching.md`).

### Bước 2: rà soát issue (bắt buộc, từng dòng)
Với **mọi** issue `open` hoặc `scheduled`, chọn đúng một hành động và ghi vào bảng mục 4 của handoff:

Cột cuối áp cho dòng `ISS-NNN` chưa chuyển; với issue GitHub dùng lệnh ở cột "Trên GitHub".

| Hành động | Khi nào | Trên GitHub | Sửa trong `issues.md` |
|---|---|---|---|
| `closed` | Đã sửa và có bằng chứng (commit, test, số đo) | `gh issue close N --comment "<bằng chứng, handoff>"` (hoặc `Fixes #N` trong PR) | Chuyển dòng xuống mục Đã đóng, ghi commit/handoff đóng |
| `scheduled → specs/NNN Txxx` | Thành việc cụ thể trong một spec | Comment task ID; thêm label `spec:NNN`; bỏ `stale` | Trạng thái `scheduled`, cột Hướng xử lý ghi task |
| `carried` | Chưa đụng tới, còn hợp lệ | Không comment. Giữ ≥ 3 → `gh issue edit N --add-label stale` | `Giữ` +1 (chỉ khi ngày handoff khác ngày `Xem lần cuối`), cập nhật `Xem lần cuối`; **ghi lý do** |
| `accepted` | Quyết định không sửa (rủi ro chấp nhận được) | `gh issue close N --reason "not planned" --comment "<lý do, ai quyết>"` | Trạng thái `accepted`, ghi lý do và ai quyết |
| `touched` | Có tiến triển nhưng chưa xong | Comment tiến triển; bỏ `stale` | `Giữ` về 0, ghi tiến triển |
| `opened` | Vấn đề mới trong phiên | `gh issue create` với label mức (`P0`/`P1`/`P2`) + loại (+ `spec:NNN`); vấn đề dữ liệu gắn làm sub-issue của issue cha; thêm vào Project #5 "Trợ lý luật dân sự" (`gh project item-add 5 --owner ghism137 --url <issue>`) và đặt trường Priority bằng label mức | — |

Luật chống dồn nợ:
- `Giữ` ≥ 3 thì **không được** `carried` tiếp: phải `scheduled` hoặc `accepted`. Nếu cần chủ dự án quyết, đưa lên
  STATE.md mục "Chờ chủ dự án quyết" và hỏi trong lời bàn giao.
- `accepted` cho issue P0 cần chủ dự án đồng ý; agent không tự quyết.
- Issue mới phát hiện trong phiên: tạo trên GitHub (body có "Mở ở handoff YYYY-MM-DD-NN"), ghi `opened #N`.
- Thao tác trên GitHub (comment, đóng, tạo) là hành động công khai: làm khi người dùng đã cho phép trong phiên.

### Bước 3: viết handoff
- Tên: `docs/handoffs/YYYY-MM-DD-NN-slug.md`; `NN` tăng dần trong ngày, bắt đầu `01`. Ngày là ngày hôm nay.
- Dùng mẫu `docs/handoffs/_TEMPLATE.md`; `phien:` là mã phiên; `prev:` là handoff mới nhất của chính phiên đó
  (phiên mới: handoff mà phiên bắt đầu từ đó).
- Ngắn: mục "Đã làm" ghi kết quả và commit/PR, không kể lại quá trình. Số đo ghi lệnh và file kết quả.
- Mục "Việc tiếp theo": 1–3 việc, mỗi việc có điểm bắt đầu cụ thể (lệnh, file, task ID).

### Bước 4: cập nhật khối của phiên mình trong `STATE.md`
Nhiều phiên cùng ghi file này. **Không ghi đè cả file, không sửa hay xóa khối của phiên khác.** Các phần:
1. **Khối phiên** `<!-- phien:<mã>:begin -->` … `<!-- phien:<mã>:end -->`: ghi đè dòng Cập nhật, Đang dở, Tiếp theo; thêm một dòng
   nhật ký lên đầu, giữ tối đa 5 dòng. Dòng cũ hơn đã có trong handoff thì bỏ. Mẫu cho phiên mới (thêm cả dòng vai trò vào bảng "Các phiên"):

   ```markdown
   <!-- phien:<mã>:begin -->
   ### Phiên `<mã>`

   **Cập nhật:** YYYY-MM-DD · **Nhánh:** `ide/...` · **Handoff:** [YYYY-MM-DD-NN](docs/handoffs/...)

   - **Đang dở:** <việc chưa xong, đang chờ gì>
   - **Tiếp theo:** <1–2 việc>

   Nhật ký:
   - DD/MM: <kết quả, một câu, có #N>
   <!-- phien:<mã>:end -->
   ```
2. **Cần chủ dự án quyết**: chỉ thêm, sửa, xóa dòng mang mã phiên mình. Dòng `chung`: phiên nào có kết quả thì sửa.
3. **Tình hình chung**: tối đa 3 gạch đầu dòng; chỉ sửa khi pha hoặc rủi ro của cả dự án đổi. Việc của một phiên không ghi ở đây.
4. Khối `<!-- status:begin -->…<!-- status:end -->`: chạy `python .Agent/scripts/status.py --write`, không sửa tay.
5. **Đi sâu**, **Chi tiết cho agent**: chỉ sửa dòng đã đổi. Lý do, số đo nằm ở handoff; STATE.md chỉ link tới.

Xung đột khi ghép nhánh: mỗi khối phiên lấy bản của chính phiên đó; khối số liệu thì chạy lại `status.py --write`.

### Bước 5: kiểm và báo
- Chạy lại chế độ `check` trong đầu: chuỗi `prev` liền, STATE trỏ đúng handoff mới.
- Không commit nếu chưa được phép. Khi được phép: commit ba file cùng một commit
  `docs(handoff): YYYY-MM-DD-NN <slug>` trên nhánh đang làm.
- Báo người dùng: link handoff, số issue đóng/mở/quá hạn, câu hỏi cần họ quyết.

## Không làm
- Không sửa handoff cũ (trừ sửa link hỏng, ghi chú rõ ở cuối file đó).
- Không xóa issue: issue sai thì đóng với lý do `invalid`.
- Không chép secret, giá trị `.env`, hay dữ liệu cá nhân của người dùng vào handoff/issue.
