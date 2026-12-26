<!--
Sync Impact Report
- Version: 1.2.0 → 1.3.0 (MINOR: nguyên tắc V thêm ngoại lệ cho kho mẫu hợp đồng: được có mẫu của bên không thuộc nhà nước, chỉ để người dùng tham khảo, bắt buộc cảnh báo, code chặn không cho LLM nhận; chủ dự án duyệt 2026-12-26; chi tiết ở spec 011 FR-003, FR-010, FR-011)
- Trước đó: 1.1.0 → 1.2.0 (MINOR: nguyên tắc VI đổi sang mức riêng tư cho đồ án, ưu tiên model tự host; Ràng buộc kỹ thuật thêm hạ tầng GCP, chiến lược model, ngân sách mới, giữ đủ UC1–UC7)
- Trước đó: 1.0.0 → 1.1.0 (MINOR: luật repo/nhánh IDE–AI Studio và quy trình handoff)
- Trước đó: (template) → 1.0.0 (ratified lần đầu)
- Nguồn: Doc_for_v2 file 1–5 (19/12/2026), AGENTS.md của repo, đánh giá 20/12/2026
- Templates: plan/spec/tasks-template dùng được nguyên trạng; "Constitution Check" trong plan phải đối chiếu 8 nguyên tắc dưới đây
- TODO: chưa có người có chuyên môn pháp lý duyệt bảng thứ bậc văn bản (nguyên tắc IV, mục Ràng buộc)
-->

# Trợ lý luật dân sự: Constitution

Trợ lý tra cứu, rà soát và soạn hợp đồng (lao động, hôn nhân và gia đình, đất đai), xây trên nền code có sẵn (LangGraph, rule engine, validator, bộ eval).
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
- Ngoại lệ duy nhất về nguồn là kho mẫu hợp đồng: được có mẫu của bên không thuộc nhà nước, gắn nhãn tham khảo. Mẫu đó
  chỉ để người dùng tự xem và luôn kèm lời cảnh báo; không vào kho luật, không làm căn cứ. Code phải chặn, không cho
  LLM nhận nội dung mẫu đó hay dựa vào nó để sinh; mẫu thiếu nhãn nguồn thì coi như mẫu tham khảo.
- Mọi tầng (retrieval, tool, rule, validator, prompt) đọc cùng một nguồn trạng thái; không tầng nào tự suy đoán riêng.

### VI. Riêng tư ở mức đồ án; tài liệu người dùng ở lại hạ tầng tự quản khi có thể
- Dự án là đồ án, chưa có người dùng thật: bảo vệ ở mức cơ bản, không đánh đổi chi phí lớn để đạt mức sản phẩm thương mại.
- Trước khi gửi tài liệu người dùng tới API bên ngoài: che PII bằng regex (CCCD, điện thoại, email, MST, số tài khoản)
  và tên các bên ở phần đầu hợp đồng; giữ nguyên số liệu cần tra soát. Tỷ lệ rò rỉ được đo nhưng không là gate.
- Tài liệu người dùng ưu tiên xử lý bằng model tự host trên VPS. API bên ngoài cho tài liệu người dùng chỉ dùng OpenAI
  (model mạnh, dự phòng, đối chứng); không gửi tới API có máy chủ đặt tại Trung Quốc. Văn bản luật công khai, không chứa
  PII, được dùng với mọi API.
- Tài liệu người dùng chỉ sống trong phiên (trong tiến trình, TTL 24 giờ); log/trace lưu bản đã che hoặc hash.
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
- Phạm vi lĩnh vực: lao động (ưu tiên, demo trước), hôn nhân và gia đình, đất đai, văn bản dùng chung. Giữ đủ các use
  case UC1–UC7; khi cần thì hạ mức chất lượng của từng phần, không cắt use case. Repo chỉ chứa dữ liệu đã qua kiểm.
- Hạ tầng: một VM GPU trên **GCP** (T4 hoặc L4) chạy embedding, reranker, model open-weight tự host (vLLM hoặc tương
  đương, endpoint tương thích OpenAI), Qdrant và backend. Spot khi phát triển, on-demand khi demo; tắt khi không dùng;
  bật cảnh báo ngân sách. Chi phí VM trong credit GCP.
- Model: open-weight tự host cho các bước khối lượng lớn (tách điều khoản, gán chủ đề, trích dữ kiện, entailment);
  OpenAI API cho bước cần model mạnh, dự phòng và đối chứng. Mọi model gọi qua một adapter tương thích OpenAI; đổi model
  bằng cấu hình, không sửa code. Chọn model theo số đo eval (chất lượng, chi phí, độ trễ).
- Ngân sách API: khoảng 20 USD OpenAI hiện có, chi thêm tối đa 30–40 USD. Mỗi lượt chạy có trần chi phí trong harness.
- Độ trễ: rà một hợp đồng 10 trang dưới khoảng 2 phút (xử lý điều khoản song song; rerank trên GPU).
- Máy dev không có GPU: thao tác nặng chạy trên VM GCP.
- Thời gian hơn 2 tháng, làm bằng agent lập trình: ưu tiên chất lượng kiến trúc và khả năng kiểm soát (spec trước code,
  CI chạy test offline cho mọi PR, eval là thước đo độ chính xác, review trước khi merge).
- Thứ bậc hiệu lực văn bản và bảng ưu tiên luật chung/chuyên ngành phải được người có chuyên môn pháp lý duyệt trước
  khi code dùng để tự chọn quy định.
- Crawl dữ liệu do người khác làm; ranh giới là chuẩn file 4 và bộ kiểm tra của spec `001-data-contract`.

## Quy trình phát triển

- Spec-driven: `/speckit-specify` → (`/speckit-clarify`) → `/speckit-plan` → `/speckit-tasks` → (`/speckit-analyze`)
  → `/speckit-implement`. Spec nằm trong `specs/NNN-ten/`.
- Repo `tro-ly-luat-dan-su`. `main` chỉ chứa code làm qua IDE, có branch protection, chỉ merge qua PR. Mỗi spec làm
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

**Version**: 1.3.0 | **Ratified**: 2026-12-20 | **Last Amended**: 2026-12-26
