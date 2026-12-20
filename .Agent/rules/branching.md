# Repo, nhánh và nguồn code

## 1. Repo

| Remote | Repo | Vai trò |
|---|---|---|
| `origin` | `github.com/ghism137/AI_Agent_Phap_Ly_v2` (public) | Repo làm việc v2 |
| `v1` | `github.com/ghism137/AI_Agent_Phap_Ly` | Lưu trữ v1, **chỉ đọc**; không đẩy gì lên |

Repo v2 giữ nguyên lịch sử v1 (tách từ commit `5cb989b`), nên mọi nhánh có chung gốc và so sánh được bằng `git diff`.
Repo public: **không commit secret, `.env`, dữ liệu cá nhân, file tài liệu người dùng tải lên.**

## 2. Nhánh: tên cho biết code từ đâu

| Nhánh | Nguồn | Luật |
|---|---|---|
| `main` | Chỉ code làm qua IDE (Claude Code, Antigravity) | Được bảo vệ: không đẩy thẳng, không force push; chỉ merge qua PR |
| `ide/NNN-ten` (vd `ide/001-data-contract`) | IDE, một spec | Tách từ `main`, làm trong `.worktrees/NNN-ten`; review rồi merge qua PR |
| `ide/fix-<slug>`, `ide/chore-<slug>` | IDE, việc nhỏ ngoài spec | Như trên |
| `ais/<yyyymmdd>-<slug>` | Google AI Studio | **Không bao giờ merge vào `main`.** Chỉ là nguồn tham khảo để thu hoạch |

## 3. Google AI Studio (`ais/*`)

- Nhánh `ais/*` **phải tách từ `main`** của repo v2. Nếu AI Studio tạo code không có chung lịch sử (repo mới, lịch sử
  trống), không merge; chỉ đọc như tài liệu tham khảo.
- Chưa rõ AI Studio có chọn được nhánh không (ISS-020). Nếu nó chỉ ghi được vào nhánh mặc định, cho nó một repo fork riêng
  và kéo về: `git remote add ais <url>` → `git fetch ais` → `git branch ais/<yyyymmdd>-<slug> ais/main`.
- Code AI Studio không theo spec và constitution; coi là prototype.

### Thu hoạch một nhánh `ais/*`

```powershell
git fetch origin
git diff --stat main...origin/ais/20261221-upload-ui        # ba chấm: chỉ phần AI Studio thêm
git diff main...origin/ais/20261221-upload-ui -- fe/src/     # xem chi tiết từng vùng
git worktree add .worktrees/fix-upload-ui -b ide/fix-upload-ui main
# trong worktree: cherry-pick commit dùng được, hoặc viết lại theo cấu trúc của main
git cherry-pick -x <hash>                                    # -x ghi nguồn vào message
```

Sau khi xong (lấy được hay không):
- Ghi vào handoff: lấy gì, bỏ gì, vì sao.
- `git tag harvested/ais-<yyyymmdd>-<slug> origin/ais/<...>` rồi `git push origin --tags`, xóa nhánh `ais/*` trên remote.
- Commit có code lấy từ AI Studio thêm dòng `Source: ai-studio (ais/<...>)` trong message.

## 4. Luồng làm một spec trong IDE

```powershell
git worktree add .worktrees/001-data-contract -b ide/001-data-contract main
# ... làm, commit trong worktree ...
git push -u origin ide/001-data-contract
gh pr create --base main --head ide/001-data-contract --fill
# reviewer agent review → sửa → merge PR trên GitHub (hoặc: gh pr merge --merge --delete-branch)
git worktree remove .worktrees/001-data-contract
```

Spec-kit xác định feature qua `.specify/feature.json` (hoặc `SPECIFY_FEATURE_DIRECTORY`), không qua tên nhánh, nên
tiền tố `ide/` không ảnh hưởng các lệnh `/speckit-*`.

## 5. Không làm

- Không merge `ais/*` vào `main` hoặc `ide/*` nguyên nhánh.
- Không đẩy lên remote `v1`.
- Không force push `main`; không tắt branch protection để đẩy cho nhanh.
