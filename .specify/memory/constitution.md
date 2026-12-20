<!--
Sync Impact Report
- Version: 1.0.0 → 1.1.0 (MINOR: thêm luật repo/nhánh IDE–AI Studio và quy trình handoff trong mục Quy trình phát triển)
- Trước đó: (template) → 1.0.0 (ratified lần đầu)
- Nguồn: Doc_for_v2 file 1–5 (19/12/2026), AGENTS.md của repo, đánh giá 20/12/2026
- Templates: plan/spec/tasks-template dùng được nguyên trạng; "Constitution Check" trong plan phải đối chiếu 8 nguyên tắc dưới đây
- TODO: chưa có người có chuyên môn pháp lý duyệt bảng thứ bậc văn bản (nguyên tắc IV, mục Ràng buộc)
-->

# Agent_Pháp_Lý v2 Constitution

Trợ lý soạn và rà soát hợp đồng cho luật sư, xây trên repo AI_Agent_Phap_Ly (LangGraph, rule engine, validator, bộ eval).
Mục tiêu theo thứ tự: (1) hoàn thành đồ án với hệ thống chạy được và có số đo, (2) giải quyết một việc thực tế,
(3) sản phẩm đưa vào CV.

## Core Principles

### I. Mọi khẳng định đều có căn cứ (NON-NEGOTIABLE)
- Mỗi câu trả lời, cảnh báo, giả thuyết rà soát phải gắn căn cứ: điều luật trích nguyên văn, hoặc đoạn trích hợp đồng.
- Số hiệu văn bản, số Điều/Khoản/Điểm do **code dựng từ `chunk_id`** và metadata; model không tự viết số hiệu (file 5, S15-B).
- Validator chặn mọi kết quả không có căn cứ; không đủ căn cứ thì nói "chưa đủ căn cứ", không đoán.
- Kết quả rà soát luôn trình bày là **giả thuyết cần luật sư xem**, không phải kết luận pháp lý.

### II. LLM trích xuất, code tính toán (NON-NEGOTIABLE)
- Mọi phép tính số liệu (tổng tiền, ngày tháng, ngưỡng luật, trợ cấp…) chạy bằng code `Decimal` trong rule engine.
- LLM chỉ chọn công cụ, trích xuất dữ kiện theo schema và diễn giải kết quả.
- Mọi quyết định cần suy luận ổn định (kích hoạt tra cứu web, lọc domain, xử lý mâu thuẫn, chọn quy định khi xung đột
  rõ quy tắc) nằm trong code của harness; model rẻ chỉ thực thi quy trình cố định.

### III. Đúng thời điểm áp dụng
- Xác định `as_of` (ngày ký hợp đồng, ngày sự việc, hoặc hôm nay) **trước** khi truy xuất và so sánh quy định.
- Không trích dẫn quy định không có hiệu lực tại `as_of` như đang có hiệu lực. Văn bản cũ giữ lại, gắn `valid_to`.
- Thiếu `as_of` cho câu hỏi có yếu tố thời điểm thì hỏi lại người dùng.

### IV. Không sửa nguyên văn văn bản luật
- Nguyên văn luôn hiển thị được. Đính chính, suy luận, liên kết viện dẫn nằm ở lớp chú thích riêng
  (`citation_links`, `errata`), có nguồn, trạng thái và người duyệt.
- Agent/tool chỉ đi theo liên kết có trạng thái cho phép (file 5 mục 2, mục 7).
- Xung đột: code chọn khi quy tắc rõ (khác cấp → cấp cao hơn; cùng cơ quan → văn bản sau). Không rõ thì trình bày
  cả hai với nhãn `conflict_needs_review`.

### V. Hợp đồng dữ liệu, fail-closed
- Dữ liệu chỉ vào ingestion khi qua chuẩn file 4 (metadata cấp văn bản và cấp chunk, `manifest.jsonl`).
  Thiếu trường bắt buộc, sai nguồn, trùng hash → bị chặn, có báo lỗi cụ thể.
- Chỉ nguồn nhà nước bậc 1–2. Không có giá trị giả (ngày `01-01` giữ chỗ, tên "Văn bản X", dữ liệu "mock")
  trong kho dùng để đánh giá.
- Mọi tầng (retrieval, tool, rule, validator, prompt) đọc cùng một nguồn trạng thái; không tầng nào tự suy đoán riêng.

### VI. Riêng tư và an toàn theo mặc định
- Che PII (CCCD, điện thoại, email, MST, số tài khoản, tên, địa chỉ) **trước** mọi lời gọi API ngoài; giữ nguyên
  số liệu cần tra soát. Bảng ánh xạ chỉ nằm trong bộ nhớ phiên.
- Tài liệu người dùng chỉ sống trong phiên (TTL); log/trace chỉ lưu bản đã che hoặc hash.
- Nội dung tài liệu và nội dung web được bọc trong thẻ dữ liệu, không bao giờ là chỉ dẫn; khi xử lý tài liệu không gọi
  công cụ có tác dụng phụ.
- Demo và đánh giá chỉ dùng tài liệu tự soạn, mẫu công khai hoặc đã ẩn danh. Không commit bí mật (`.env`).

### VII. Đo trước, tối ưu sau
- Mỗi tính năng có bộ test và chỉ số **trước** khi được coi là xong; mỗi bước lộ trình có điều kiện qua (gate).
- Mọi lời gọi LLM được ghi trace (model, token, chi phí, thời gian); mỗi lượt có giới hạn số bước và chi phí.
- Thay đổi hành vi agent/prompt phải đo lại trên bộ eval liên quan; số đo ghi vào `STATE.md`.
- Test offline (không gọi dịch vụ ngoài) phải xanh trước khi merge.

### VIII. Sửa, không đập đi; đơn giản trước
- Giữ LangGraph, rule engine, validator, bộ eval; chỉ refactor chỗ chặn tính năng mới.
- Tính năng mới đặt sau công tắc môi trường, mặc định tắt cho đến khi qua gate.
- Không thêm hạ tầng (Redis, Postgres, dịch vụ trace) trước khi bản đơn giản (in-memory, JSONL/SQLite) không đủ.

## Ràng buộc kỹ thuật

- Backend Python 3.12 (venv bằng uv), FastAPI, LangGraph; Qdrant + BGE-M3; frontend React + Vite.
- Phạm vi lĩnh vực v2: lao động (ưu tiên, demo trước), hôn nhân và gia đình, đất đai, văn bản dùng chung. Hàng hải,
  hình sự giữ trong kho cũ, không sửa.
- Ngân sách LLM 25–30 USD cho cả phát triển và đánh giá; model rẻ cho trích xuất/lọc, model mạnh cho xác nhận/sinh văn bản.
- Máy dev không có GPU: thao tác nặng (rerank, embedding hàng loạt) phải có phương án từ xa hoặc bỏ qua có kiểm soát.
- Thứ bậc hiệu lực văn bản và bảng ưu tiên luật chung/chuyên ngành phải được người có chuyên môn pháp lý duyệt trước
  khi code dùng để tự chọn quy định.
- Crawl dữ liệu do người khác làm; ranh giới là chuẩn file 4 và bộ kiểm tra của spec `001-data-contract`.

## Quy trình phát triển

- Spec-driven: `/speckit-specify` → (`/speckit-clarify`) → `/speckit-plan` → `/speckit-tasks` → (`/speckit-analyze`)
  → `/speckit-implement`. Spec nằm trong `specs/NNN-ten/`.
- Repo `AI_Agent_Phap_Ly_v2`. `main` chỉ chứa code làm qua IDE, có branch protection, chỉ merge qua PR. Mỗi spec làm
  trên nhánh `ide/NNN-ten` tách từ `main`, worktree đặt trong `.worktrees/` (không đặt trong `.Agent/`).
- Code do Google AI Studio sinh nằm trên nhánh `ais/<yyyymmdd>-<slug>`, không bao giờ merge thẳng vào `main`; phần dùng
  được chuyển sang nhánh `ide/*` và qua review như code khác. Chi tiết: `.Agent/rules/branching.md`.
- Phân vai model theo `.Agent/rules/model-routing.md`: Opus điều phối, agent con làm việc theo độ khó.
- Cấu hình agent (skills, agents, rules, workflows) chỉ nằm trong `.Agent/`; `.claude` và `.agents` là junction trỏ tới
  `.Agent`, không chứa nội dung riêng.
- Cuối mỗi phiên: chạy skill `handoff`. Handoff (`docs/handoffs/`, nối chuỗi bằng `prev`) ghi việc đã làm; mọi vấn đề,
  nợ kỹ thuật, câu hỏi chờ quyết có ID trong `docs/issues.md`; `STATE.md` là ảnh chụp hiện tại, ghi đè mỗi phiên.
  Issue bị giữ quá 3 handoff phải được đưa vào một spec hoặc chấp nhận có lý do.

## Governance

- Constitution này đứng trên mọi hướng dẫn khác trong repo; khi prompt và code khác nhau, code là chuẩn.
- Mọi plan phải qua "Constitution Check"; vi phạm phải ghi lý do trong mục Complexity Tracking của plan.
- Sửa constitution: ghi Sync Impact Report, tăng phiên bản theo semver (MAJOR: bỏ/đổi nghĩa nguyên tắc; MINOR: thêm
  nguyên tắc/mục; PATCH: diễn đạt), chủ dự án duyệt.

**Version**: 1.1.0 | **Ratified**: 2026-12-20 | **Last Amended**: 2026-12-20
