# Repo, nhánh và nguồn code

## 1. Repo

| Remote | Repo | Vai trò |
|---|---|---|
| `origin` | `github.com/ghism137/tro-ly-luat-dan-su` (public) | Repo làm việc |
| `v1` | `github.com/ghism137/AI_Agent_Phap_Ly` | Lưu trữ v1, **chỉ đọc**; không đẩy gì lên |

Repo public: **không commit secret, `.env`, dữ liệu cá nhân, file tài liệu người dùng tải lên.**

## 2. Nhánh: tên cho biết code từ đâu

| Nhánh | Nguồn | Vào `main` |
|---|---|---|
| `main` | Chỉ code làm qua IDE | Được bảo vệ: chỉ qua PR, CI xanh, không force push |
| `ide/NNN-ten`, `ide/fix-*`, `ide/chore-*` | IDE (Claude Code, Antigravity) | PR |
| `ide/<mục>--<job>` | Job song song trong một mục | Không PR; `wt.py merge-child` gộp về nhánh mục |
| `ais/<yyyymmdd>-<slug>` | Google AI Studio | **Không bao giờ merge.** Chỉ thu hoạch (mục 5) |

Worktree, khóa ghi, phân job cho agent: `.Agent/rules/jobs.md`.

## 3. Luồng một mục

```bash
python .Agent/scripts/wt.py new 001-data-contract        # ide/001-data-contract từ origin/main
# ... giao job, commit trong worktree (trailer Job:/Agent:) ...
git push -u origin ide/001-data-contract
gh pr create --base main --fill
# reviewer agent review → sửa → CI xanh → báo chủ dự án; CHỦ DỰ ÁN tự merge (R-owner, mục 4)
python .Agent/scripts/wt.py prune --yes
```

## 4. Ba luật giữ `main` khỏe

**R-sync: không để nhánh lệch xa `main`.**
- Đầu mỗi phiên làm trên một mục: `wt.py sync <mục>` (merge `origin/main` vào nhánh; merge, không rebase, vì nhánh đã
  đẩy lên và có thể nhiều bên giữ).
- Mục lớn mở PR theo từng user story, không chờ xong cả spec. Mục tiêu: nhánh sống ≤ ~1 tuần.
- `status.py` cảnh báo nhánh lệch > 30 commit hoặc commit cuối > 7 ngày.

**R-gate: CI là cổng vào `main`.** Workflow `.github/workflows/ci.yml` (job `backend-tests`) chạy test offline cho mọi
PR và là check bắt buộc trong branch protection. Test cần Qdrant/GPU/mạng phải tự skip khi thiếu dịch vụ; chạy thật trên
VM. Không tắt check để merge cho nhanh.

**R-owner: chỉ chủ dự án merge vào `main` và duyệt spec** (chủ dự án chốt 23/12/2026).
- Agent **không** merge PR vào `main` bằng bất kỳ cách nào: `gh pr merge` (có hay không có `--admin`), auto-merge, gọi
  API, bấm trên web. Lời đồng ý trong chat cũng không thay được: agent đưa số PR, tình trạng CI và lệnh, chủ dự án tự chạy.
- Agent không approve PR, không sửa hay tắt ruleset `main-guard`, branch protection, CODEOWNERS để merge được.
- Chủ dự án merge PR đứng tên mình trên web bằng ô "Merge without waiting for requirements to be met (bypass rules)",
  hoặc tự chạy `gh pr merge <N> --merge --admin`; ô này bỏ qua cả CI nên xem CI xanh trước.
- Agent chỉ đề xuất và sửa nội dung spec. Dòng `**Status**` của spec do chủ dự án quyết định; agent không tự chuyển
  `Draft` sang trạng thái đã duyệt. PR sửa spec được merge **không** có nghĩa là spec đã duyệt.
- **Mọi sửa đổi spec phải nằm trong một commit** (chủ dự án chốt 24/12/2026): commit riêng, không trộn với code hay dữ liệu;
  tiêu đề nêu số spec, thân nêu mã FR/task đổi, đổi gì, ai quyết và ngày. Không để sửa đổi spec chưa commit khi kết thúc phiên.
- Không áp dụng cho `wt.py merge-child` (gộp job con về nhánh mục) và `wt.py sync` (đưa `main` vào nhánh).
- Trước khi đẩy thêm commit vào nhánh đã mở PR: kiểm PR còn mở; đã merge thì mở PR mới.

## 5. Thu hoạch `ais/*`

- `ais/*` phải tách từ `main` (chung lịch sử). Không chung lịch sử thì chỉ đọc như tài liệu. Cách AI Studio đẩy code: #32.
- Xem phần AI Studio thêm: `git diff --stat main...origin/ais/<x>` (ba chấm).
- Lấy phần dùng được vào một mục `ide/fix-*` (`wt.py new fix-<slug>`): `git cherry-pick -x <hash>` hoặc viết lại theo
  cấu trúc của `main`; commit thêm dòng `Source: ai-studio (ais/<x>)`.
- Xong: ghi vào handoff lấy gì, bỏ gì; `git tag harvested/ais-<x> origin/ais/<x>`, đẩy tag, xóa nhánh `ais/*` trên remote.

## 6. Không làm

- Không merge `ais/*` nguyên nhánh. Không đẩy lên remote `v1`. Không force push `main`, không tắt branch protection.
- Không commit trên `main` ở máy (kể cả bản checkout chính): hook `.Agent/hooks/pre-commit` chặn. Bản checkout chính chỉ
  `git pull --ff-only`; mọi sửa đổi làm trong worktree `ide/*`. Trên GitHub, ruleset `main-guard` chặn đẩy thẳng lên `main`.

Spec-kit xác định feature qua `.specify/feature.json`, không qua tên nhánh, nên tiền tố `ide/` không ảnh hưởng `/speckit-*`.
