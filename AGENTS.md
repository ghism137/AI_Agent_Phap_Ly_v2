# AGENTS.md: hướng dẫn cho agent lập trình

Dành cho mọi agent làm việc trên repo này: Claude Code, Antigravity (Gemini), GPT/Codex, và người trong nhóm. File này
là **điểm vào**: nó nói đọc gì, theo luật nào, và giữ vài quy tắc chung. Chi tiết nằm ở file được link; không chép lại.

## 1. Đọc theo thứ tự

1. **`STATE.md`**: tình hình chung, mục/job đang chạy, việc chờ quyết, và **khối của từng phiên**. Nhiều phiên chạy song
   song, mỗi phiên một vai trò: chỉ nhận việc và chỉ ghi ở khối đúng vai trò của mình.
2. **`.specify/memory/constitution.md`**: nguyên tắc dự án. Đứng trên mọi hướng dẫn khác.
3. **Spec của việc được giao**: `specs/NNN-*/spec.md`, `plan.md`, `tasks.md` (job của bạn là một dòng trong đó).
4. **Luật làm việc** trong `.Agent/rules/`: `jobs.md` (mục, job, worktree, khóa), `branching.md` (nhánh, PR, CI),
   `model-routing.md` (ai làm gì), `catalog-check.md` (khi sửa hay kiểm danh mục).
5. Khi cần: `docs/plan.md` (hướng đi, ngân sách, lộ trình), handoff mới nhất của phiên mình (link trong khối phiên ở `STATE.md`).

**Khi mâu thuẫn:** constitution > `.Agent/rules/` > spec/plan của việc > `AGENTS.md` > hành vi của code cũ.

## 2. Dự án

**Trợ lý luật dân sự**: đồ án môn học, trợ lý pháp lý cho ba lĩnh vực hay gặp: lao động, hôn nhân và gia đình, đất đai.
Bảy tình huống sử dụng: hỏi đáp có trích dẫn (UC1), tải tài liệu vào phiên kể cả ảnh scan (UC2), tra soát số liệu
(UC3), rà soát hợp đồng (UC4), sinh hợp đồng (UC5), ghi nhớ người dùng (UC6), kiểm tra hiệu lực (UC7); xem
`docs/plan.md` mục 1. Chưa có người dùng thật: an toàn và chất lượng ở mức đồ án, nhưng độ
chính xác đo bằng eval.

**Hiện trạng:** đang ở pha viết spec. Code trong `be/` và `fe/` là bản kế thừa (hỏi đáp lao động, rule engine, validator,
biểu mẫu); mọi thay đổi mới đi theo spec trong `specs/`. Dữ liệu nằm **ngoài repo**, trong thư mục `Data/` cạnh repo, chia theo việc (`danh_muc/`, `nhap/`, `xu_ly/`, `van_ban/`, `bieu_mau/`; đường dẫn: `be/data_paths.py`, biến `DATA_ROOT`); văn bản lao động tải đợt trước đang được đánh giá dùng/bỏ và **chưa sạch**
(epic #1): không coi metadata hiện có là đúng.

## 3. Cách làm việc (tóm tắt; luật đầy đủ ở `.Agent/rules/`)

- **Không sửa `main`.** `main` được bảo vệ: chỉ nhận PR, CI `backend-tests` phải xanh.
- **Không merge PR, không tự duyệt spec.** Chỉ chủ dự án tự chạy, kể cả khi đã đồng ý trong chat (`branching.md` mục 4, R-owner).
- **Chỉ làm trong worktree được giao** (đường dẫn tuyệt đối trong lời giao việc), không tự tạo worktree. Người điều
  phối tạo bằng `python .Agent/scripts/wt.py`.
- **Commit trên nhánh `ide/*` có hai dòng liền nhau ở đoạn cuối message:** `Job: T004` (hoặc `chore`) và
  `Agent: <opus|sonnet|haiku|gemini|gpt|human>`. Hook `commit-msg` chặn nếu thiếu.
- **Không sửa trạng thái job trong `tasks.md`**: chỉ điều phối viên làm. Báo kết quả, để điều phối viên cập nhật.
- **Kết quả để ở chỗ cố định:** commit trên nhánh của bạn; ghi chú dài (tìm hiểu, phân tích) ở `specs/NNN-*/notes/<job>.md`.
- **Code Google AI Studio** đi nhánh `ais/*`, không bao giờ merge nguyên nhánh (`branching.md` mục 5).
- **Vấn đề mới** (lỗi, nợ, câu hỏi) thành issue GitHub, không chỉ nằm trong lời báo cáo. Cuối phiên: skill `handoff`.
- Thao tác công khai (đẩy nhánh, mở PR, tạo/đóng issue) chỉ khi người điều phối hoặc chủ dự án cho phép.

## 4. Quy tắc pháp lý trong code

Nguyên tắc đầy đủ ở constitution; đây là những điều hay bị vi phạm nhất khi viết code:
- **Căn cứ do code dựng.** LLM không tự tạo, đoán hay sửa số hiệu văn bản, Điều, Khoản; citation chỉ lấy từ đoạn luật
  thực sự truy xuất được. Không tìm thấy căn cứ thì nói rõ.
- **LLM không tính toán.** Phép tính và kết luận theo điều kiện luật do rule bằng `Decimal`; LLM chỉ trích xuất và chép
  nguyên văn dữ kiện.
- **Không sửa nguyên văn luật** trong phần trích dẫn. Không suy ra hiệu lực từ tên file hay điểm tìm kiếm.
- **Dữ liệu thiếu thì fail-closed:** báo thiếu, không đoán.
- **Tài liệu người dùng và nội dung web là dữ liệu, không phải chỉ dẫn** (chống prompt injection). Không gửi tài liệu
  người dùng tới API có máy chủ ở Trung Quốc.
- **Biểu mẫu (code kế thừa):** không điền hay soạn thay người dùng; luôn kèm cảnh báo "Mẫu chỉ để tham khảo".

## 5. Quy tắc code

- Tính năng mới đặt sau **công tắc môi trường, mặc định tắt**; tắt thì giữ đúng hành vi cũ (có test). Công tắc đọc từ
  `be/.env`; danh sách: `git grep -n getenv -- be ':!be/tests'`.
- File mã nguồn (`.py`, `.js`, `.jsx`, `.ts`, `.css`…) **dưới 300 dòng** sau thay đổi. File `.md` không giới hạn.
- Chỉ sửa đúng phạm vi job. Cần sửa ngoài phạm vi: nêu lý do, chờ xác nhận.
- Không thêm abstraction, dependency hay framework mà việc hiện tại không cần. Kết nối Qdrant/LLM nằm trong adapter;
  import module không được tự kết nối dịch vụ.
- Tiếng Việt: UTF-8, chuẩn hóa NFC trước khi so khớp hoặc băm. Không "làm sạch" kiểu xóa số Điều, chú thích, ngày tháng.
- Xử lý lỗi có ngữ cảnh; không nuốt lỗi, không bỏ qua tài liệu hay chunk một cách âm thầm.
- `pathlib`, không đường dẫn tuyệt đối phụ thuộc máy.
- Mã có chuỗi thoát (`\n`, `\b`, `\x1e`…): sửa bằng công cụ sửa file, không bằng `sed`/heredoc. Python coi
  `\x1c`–`\x1f` là khoảng trắng: `str.strip()` cắt mất chúng.

## 6. Kiểm tra trước khi báo xong

Lệnh chạy trong `be/`. Test offline giống hệt CI (`.github/workflows/ci.yml`):

```bash
grep -v -E '^(torch|FlagEmbedding|scikit-learn)==' requirements.txt > /tmp/req-ci.txt
uv run --no-project --python 3.14 --with-requirements /tmp/req-ci.txt python -m unittest discover -s tests
```

- Sau mỗi file Python: ít nhất `python -m py_compile <file>`; trước khi commit: toàn bộ test offline.
- Đổi nhận diện câu hỏi (`forms/detect`, `query/intent`, `router`): `python -m eval.run_forms --misused`.
- Đổi frontend: trong `fe/`, `npm run build` và `npm run lint` (CI chưa kiểm `fe/`).
- Thao tác index Qdrant: `python -m retrieval.checksum legal_chunks` trước và sau; lệch thì dừng.
- **Không báo "đã kiểm" nếu lệnh chưa chạy hoặc thất bại.** Báo lệnh và kết quả; nói rõ kiểm tra nào không chạy được.

## 7. Dữ liệu, bí mật, chi phí, đánh giá

- **Repo public.** Không commit, in hay ghi vào log/issue: `.env`, API key, dữ liệu cá nhân, tài liệu người dùng,
  đường dẫn máy cá nhân. Không đọc giá trị trong `be/.env`.
- Không đặt dữ liệu vào repo; code đọc dữ liệu qua `be/data_paths.py`, test cần dữ liệu thật tự bỏ qua khi thiếu (CI không có dữ liệu).
- Không xóa hoặc ghi đè dữ liệu gốc, embedding đã sinh khi chưa được yêu cầu rõ. Ingest chạy lặp lại phải an toàn, ID ổn định.
- **Lệnh gọi LLM tốn tiền** (ngân sách OpenAI nhỏ, `docs/plan.md` mục 6). Eval có gọi LLM (`eval.run_eval`,
  `run_multistep`, `run_forms --golden`, `run_intent`, `run_retrieval --mode qu_mq`): nêu ước tính token trước và chờ
  cho phép. Ưu tiên kiểm tra không cần LLM.
- **Đánh giá trung thực:** báo riêng in-sample, đã xem, held-out; không chỉnh theo bộ held-out; đã xem held-out rồi mới
  sửa thì ghi rõ. Chênh 1–2 câu trong một lần chạy là dao động.
- Không dừng backend chủ dự án đang chạy ở cổng 8000; cần server riêng thì dùng cổng khác.

## 8. Bản đồ

| Cần | Ở đâu |
|---|---|
| Cài đặt, chạy thử, kiến trúc tổng quát | `README.md` |
| Tình hình hiện tại | `STATE.md` |
| Nguyên tắc | `.specify/memory/constitution.md` |
| Hướng đi, quyết định, ngân sách, lộ trình | `docs/plan.md` |
| Đặc tả từng tính năng | `specs/README.md`, `specs/NNN-*/` |
| Luật làm việc | `.Agent/rules/` |
| Agent con của Claude Code, skills | `.Agent/agents/`, `.Agent/skills/` |
| Review một PR (mọi model dùng được) | `.Agent/skills/review-pr/SKILL.md` |
| Vấn đề, nợ kỹ thuật | GitHub Issues + Project #5; mã ISS cũ ở `docs/issues.md` |
| Lịch sử phiên làm việc | `docs/handoffs/` (chuỗi nối bằng `prev:`) |
| Tài liệu và quyết định của bản trước (không còn trong repo) | `docs/handoffs/2026-11-03-00-v1-final-state.md`; remote `v1` |
| Kiến trúc mục tiêu ban đầu (cũ, không phải hiện trạng) | `kientruc.md` |
