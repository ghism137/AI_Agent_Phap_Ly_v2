---
name: "handoff"
description: "Write the end-of-session handoff for Agent_Phap_Ly v2: review every open issue in docs/issues.md (close, schedule into a spec task, carry with reason, or accept), write a linked handoff in docs/handoffs/, and overwrite STATE.md. Use at the end of a work session, before switching agent/tool, or when asked to 'handoff', 'bàn giao', 'cập nhật state'. With argument 'check': only audit the chain and the issue register, change nothing."
argument-hint: "[check] | [tiêu đề ngắn của phiên]"
---

# Handoff (bàn giao cuối phiên)

Ba file, ba vai trò. Không trộn:

| File | Vai trò | Cách ghi |
|---|---|---|
| `docs/handoffs/YYYY-MM-DD-NN-slug.md` | Nhật ký: phiên này đã làm gì | Tạo mới mỗi phiên; **không sửa handoff cũ** |
| `docs/issues.md` | Sổ vấn đề và nợ kỹ thuật, có ID | Sửa tại chỗ: thêm, đổi trạng thái, chuyển sang mục Đã đóng |
| `STATE.md` | Ảnh chụp hiện tại, tối đa ~1 trang | Ghi đè toàn bộ |

Vấn đề và nợ **không bao giờ** chỉ nằm trong văn bản handoff: phải có dòng `ISS-NNN` trong `docs/issues.md`.

## Chế độ `check` (chỉ đọc)

Báo cáo, không sửa file:
1. Chuỗi: mỗi handoff có `prev:` trỏ tới file đang tồn tại; chỉ có một gốc (`prev: (gốc chuỗi)`).
2. `STATE.md` trỏ tới handoff mới nhất (tên file lớn nhất theo thứ tự chữ).
3. Issue `open` có `Giữ` ≥ 3 → **quá hạn**, phải xử lý ở phiên này.
4. Issue `scheduled` trỏ tới task không còn trong `specs/NNN-*/tasks.md`, hoặc task đó đã `[X]` mà issue chưa đóng.
5. Issue có cột `Mở ở` trỏ tới handoff không tồn tại.

## Chế độ viết (mặc định)

### Bước 1: thu thập (không đoán)
- `git status`, `git log --oneline` từ commit ghi trong handoff trước; `git branch -a`, `git worktree list`.
- Đọc `STATE.md`, handoff mới nhất, `docs/issues.md`.
- Nếu có nhánh `ais/*` mới: ghi vào STATE.md mục "Nhánh ais chờ xử lý" (xem `.Agent/rules/branching.md`).

### Bước 2: rà soát issue (bắt buộc, từng dòng)
Với **mọi** issue `open` hoặc `scheduled`, chọn đúng một hành động và ghi vào bảng mục 4 của handoff:

| Hành động | Khi nào | Sửa trong `issues.md` |
|---|---|---|
| `closed` | Đã sửa và có bằng chứng (commit, test, số đo) | Chuyển dòng xuống mục Đã đóng, ghi commit/handoff đóng |
| `scheduled → specs/NNN Txxx` | Thành việc cụ thể trong một spec | Trạng thái `scheduled`, cột Hướng xử lý ghi task |
| `carried` | Chưa đụng tới, còn hợp lệ | `Giữ` +1 (chỉ khi ngày handoff khác ngày `Xem lần cuối`), cập nhật `Xem lần cuối`; **ghi lý do** |
| `accepted` | Quyết định không sửa (rủi ro chấp nhận được) | Trạng thái `accepted`, ghi lý do và ai quyết |
| `touched` | Có tiến triển nhưng chưa xong | `Giữ` về 0, ghi tiến triển |

Luật chống dồn nợ:
- `Giữ` ≥ 3 thì **không được** `carried` tiếp: phải `scheduled` hoặc `accepted`. Nếu cần chủ dự án quyết, đưa lên
  STATE.md mục "Chờ chủ dự án quyết" và hỏi trong lời bàn giao.
- `accepted` cho issue P1 cần chủ dự án đồng ý; agent không tự quyết.
- Issue mới phát hiện trong phiên: thêm vào `issues.md` (ID tiếp theo, `Mở ở` = handoff đang viết), ghi `opened`.

### Bước 3: viết handoff
- Tên: `docs/handoffs/YYYY-MM-DD-NN-slug.md`; `NN` tăng dần trong ngày, bắt đầu `01`. Ngày là ngày hôm nay.
- Dùng mẫu `docs/handoffs/_TEMPLATE.md`; `prev:` là tên file handoff mới nhất trước đó.
- Ngắn: mục "Đã làm" ghi kết quả và commit/PR, không kể lại quá trình. Số đo ghi lệnh và file kết quả.
- Mục "Việc tiếp theo": 1–3 việc, mỗi việc có điểm bắt đầu cụ thể (lệnh, file, task ID).

### Bước 4: ghi đè `STATE.md`
Theo khung hiện có của `STATE.md`: vị trí (repo, nhánh, worktree, feature spec-kit), đang làm/tiếp theo, chờ quyết định,
issue P1 đang mở, môi trường, 5 handoff gần nhất. Không chép lại nội dung handoff; link tới nó.

### Bước 5: kiểm và báo
- Chạy lại chế độ `check` trong đầu: chuỗi `prev` liền, STATE trỏ đúng handoff mới.
- Không commit nếu chưa được phép. Khi được phép: commit ba file cùng một commit
  `docs(handoff): YYYY-MM-DD-NN <slug>` trên nhánh đang làm.
- Báo người dùng: link handoff, số issue đóng/mở/quá hạn, câu hỏi cần họ quyết.

## Không làm
- Không sửa handoff cũ (trừ sửa link hỏng, ghi chú rõ ở cuối file đó).
- Không xóa issue: issue sai thì đóng với lý do `invalid`.
- Không chép secret, giá trị `.env`, hay dữ liệu cá nhân của người dùng vào handoff/issue.
