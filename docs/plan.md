# Trợ lý luật dân sự: kế hoạch tổng hợp

Bản 20/12/2026. Bản gốc: `docs/plan.md` trong repo [ghism137/tro-ly-luat-dan-su](https://github.com/ghism137/tro-ly-luat-dan-su). Việc cụ thể và tiến độ theo dõi trên [GitHub Project "Trợ lý luật dân sự"](https://github.com/users/ghism137/projects/5); tài liệu này chỉ tổng hợp hướng đi và các quyết định.

## 1. Dự án là gì

Trợ lý AI tra cứu, rà soát và soạn hợp đồng theo pháp luật Việt Nam cho ba mảng luật dân sự thường gặp: lao động, hôn nhân và gia đình, đất đai. Mỗi khẳng định gắn với Điều/Khoản cụ thể của văn bản còn hiệu lực tại thời điểm được hỏi. Đây là đồ án, chưa có người dùng thật.

Mục tiêu theo thứ tự: hoàn thành đồ án với hệ thống chạy được và có số đo; giải quyết một việc thực tế; sản phẩm đưa vào CV.

| Mã | Tính năng | Kết quả |
|---|---|---|
| UC1 | Hỏi đáp pháp luật | Câu trả lời có trích dẫn Điều/Khoản |
| UC2 | Tải tài liệu vào phiên | docx, PDF, ảnh scan → văn bản đã che PII, tách điều khoản |
| UC3 | Tra soát số liệu | Sai lệch số liệu, có vị trí và cách tính (code tính) |
| UC4 | Rà soát hợp đồng | Giả thuyết trái luật, xung đột, thiếu nội dung bắt buộc, mơ hồ; kèm căn cứ |
| UC5 | Sinh hợp đồng | Bản nháp đủ nội dung bắt buộc, đã qua rà soát |
| UC6 | Memory | Phản hồi và sở thích dùng lại ở phiên sau |
| UC7 | Kiểm tra hiệu lực | Tình trạng hiệu lực từ nguồn chính thống, cảnh báo văn bản đã bị thay |

Giữ đủ bảy use case. Khi cần, hạ mức chất lượng hoặc bảo mật của từng phần, không cắt use case.

## 2. Nguyên tắc (tóm tắt constitution v1.3.0)

- Mọi khẳng định có căn cứ; số hiệu văn bản và Điều/Khoản do code dựng từ `chunk_id`, không do model viết.
- LLM trích xuất, code tính toán (số học `Decimal` trong rule engine).
- Đúng thời điểm: xác định `as_of` trước khi truy xuất; không trích quy định hết hiệu lực như còn hiệu lực.
- Không sửa nguyên văn luật; đính chính và liên kết nằm ở lớp chú thích riêng.
- Dữ liệu sai thì chặn: chỉ nguồn nhà nước bậc 1–2, đủ metadata theo chuẩn crawl.
- Riêng tư ở mức đồ án: che PII bằng regex trước khi gửi ra API ngoài; tài liệu người dùng ưu tiên model tự host; API ngoài chỉ OpenAI; không gửi tài liệu người dùng tới API có máy chủ tại Trung Quốc.
- Đo trước, tối ưu sau: mọi thay đổi prompt/model có số đo trên eval; mọi lời gọi LLM có trace và trần chi phí.
- Sửa, không đập đi; đơn giản trước (in-memory, SQLite trước Redis, Postgres).

## 3. Quyết định đã chốt

| Chủ đề | Quyết định | Issue |
|---|---|---|
| Phạm vi | Giữ UC1–UC7, ba lĩnh vực; lao động làm trước | — |
| Hạ tầng | Một VM GPU trên GCP chạy embedding, reranker, model tự host, Qdrant, backend | #35 |
| Model | Open-weight tự host là chính; OpenAI cho bước khó, dự phòng, đối chứng; một adapter tương thích OpenAI; chọn theo eval | #36 |
| Kiến trúc | Pipeline rà soát do code điều khiển, tách khỏi agent chat; dùng chung truy xuất, validator, trích dẫn | #37 |
| Rà soát | Checklist nội dung bắt buộc và bảng chủ đề → quy định thay cho RAG mở từng điều khoản; so cặp chỉ trong cùng chủ đề | #37, #38 |
| Rerank | Chạy trên GPU của VM, theo lô cho cả hợp đồng | #16 |
| Entailment | Làm ngay cho khẳng định có số liệu, bằng model tự host | #19 |
| Phiên tài liệu | Trong tiến trình, TTL 24 giờ | #20 |
| Kiểm tra hiệu lực | Đọc trực tiếp vbpl.vn, cache theo `doc_id` 7–30 ngày | #21 |
| Ảnh scan | VLM/OCR tự host; OpenAI vision chỉ cho ảnh giả lập, công khai hoặc đã ẩn danh; che PII sau OCR | #22 |
| Memory | SQLite, một người dùng | #23 |
| Đánh giá | Bộ hợp đồng tổng hợp có cài lỗi sẵn, chấm tự động; dev và held-out tách riêng | #39 |
| Kiểm soát | CI chạy test offline cho mọi PR, là check bắt buộc của `main` | #40 |
| Dữ liệu lao động | Tạm gác; quay lại trước bước rà soát | #1 |

Chưa quyết: #17 lưu file gốc văn bản luật (git, Git LFS hay ngoài repo); #18 router lĩnh vực (lọc cứng hay lọc mềm).

## 4. Kiến trúc

Hai luồng dùng chung một lõi.

- **Chat hỏi đáp (UC1, UC7):** agent LangGraph hiện có. Truy xuất (Qdrant, BGE-M3, reranker) → trả lời → validator → trích dẫn do code dựng.
- **Pipeline rà soát (UC2–UC5):** nhận file → trích chữ (OCR nếu là ảnh) → che PII → tách điều khoản và gán chủ đề → tra soát số liệu (rule engine) → đối chiếu checklist nội dung bắt buộc → đối chiếu quy định theo chủ đề → so cặp điều khoản cùng chủ đề → validator → báo cáo giả thuyết có căn cứ. Điều khoản xử lý song song.
- **Lõi dùng chung:** adapter model (tự host hoặc OpenAI qua cấu hình), truy xuất có lọc `as_of`, validator, dựng trích dẫn, harness ghi trace và chi phí.
- **Memory (UC6):** SQLite, đọc trước khi xử lý, ghi khi người dùng xác nhận.

Mục tiêu độ trễ: rà một hợp đồng 10 trang dưới khoảng 2 phút. Ước lượng với xử lý song song và rerank trên GPU: 30–60 giây cho 30 điều khoản; cần đo.

## 5. Hạ tầng và model

**VM đề xuất:** `g2-standard-8` (1× GPU L4 24 GB, 8 vCPU, 32 GB RAM), region `us-central1`. L4 chạy được model khoảng 14B hoặc MoE khoảng 30B (4-bit); T4 16 GB chỉ chạy được model khoảng 7–8B, yếu với tiếng Việt pháp lý.

Thành phần trên VM, chạy bằng Docker Compose: vLLM (endpoint tương thích OpenAI), BGE-M3, reranker, Qdrant, backend FastAPI, frontend.

Môi trường được viết thành code trong repo (`docker-compose.yml`, script khởi tạo VM, `.env.example`), để dựng lại trên VM mới trong 30–60 phút. Model tải lại từ Hugging Face; index Qdrant dựng lại từ dữ liệu; image VM chỉ là bản sao lưu.

**Phân vai model:**

| Bước | Model |
|---|---|
| Tách điều khoản, gán chủ đề, trích dữ kiện, entailment, đọc ảnh scan | Open-weight tự host |
| Phán đoán khó khi model tự host không chắc, sinh hợp đồng | OpenAI |
| Mốc đối chứng chất lượng trên eval | OpenAI |
| Soạn nháp bảng quy định từ văn bản luật công khai (không PII) | Bất kỳ API nào |

Ứng viên model cụ thể chọn bằng cách chạy 2–3 model tự host và một model OpenAI trên cùng bộ eval (#36).

## 6. Ngân sách

**GCP** (giá ước lượng theo giờ cho cả máy `g2-standard-8`; cần kiểm lại trên Google Cloud Pricing Calculator):

| | us-central1 | asia-southeast1 |
|---|---|---|
| Spot | ~$0.51 | ~$0.63 |
| On-demand | ~$0.85 | ~$1.05 |

| Kịch bản (~10 tuần) | Giờ dùng | us-central1 | asia-southeast1 |
|---|---|---|---|
| Tiết kiệm | 150 giờ spot | ~$100–120 | ~$125–145 |
| Vừa (đề xuất) | 300 giờ spot + 20 giờ on-demand | ~$195–215 | ~$240–260 |
| Cao | 500 giờ spot + 50 giờ on-demand | ~$325–345 | ~$400–420 |

Đã gồm ổ đĩa 100–150 GB (~$10–20/tháng khi VM tắt).

**Ba tài khoản GCP xoay vòng.** Mỗi thành viên có một tài khoản riêng (thẻ và danh tính riêng), mỗi tài khoản $300 credit trong 90 ngày, tổng $900. Dùng lần lượt, không song song:

| Giai đoạn | Tài khoản | Việc |
|---|---|---|
| Từ khi bắt đầu dùng GPU | A (chủ dự án) | Đăng ký → nâng lên trả phí (bắt buộc để gắn GPU) → xin quota L4 → phát triển |
| Khoảng 2 tuần trước khi credit A hết | B | Đăng ký, nâng cấp, xin quota sớm |
| Khi chuyển | A → B | Dựng lại môi trường trên B; tắt billing của A |
| Eval chính thức và demo | C | Mở khi B sắp cạn credit |

Thành viên khác làm việc chung qua quyền IAM trên project đang dùng. Mọi thứ quan trọng (kết quả eval, trace, cấu hình) lưu trong repo, không chỉ nằm trong tài khoản cũ.

Kiểm soát chi phí: cảnh báo ngân sách 50/100/200 USD ở mỗi tài khoản; script tự tắt VM khi rảnh 30 phút; spot khi phát triển, on-demand chỉ khi demo hoặc eval chính thức; lưu model trên ổ đĩa để khởi động lại nhanh khi spot bị thu hồi.

**API:** OpenAI khoảng 20 USD sẵn có, chi thêm tối đa 30–40 USD. Ước lượng chi phí rà một hợp đồng bằng model API rẻ khoảng $0.02–0.03; phần lớn khối lượng chạy trên model tự host nên chi phí token chủ yếu đến từ bước khó và eval đối chứng.

| Khoản | Số tiền | Nguồn |
|---|---|---|
| GCP (kịch bản Vừa) | ~$200–260 | Credit, tối đa $900 qua ba tài khoản |
| OpenAI | ~$20 + $30–40 | Chủ dự án |

## 7. Lộ trình

Mỗi bước có điều kiện qua (gate); chưa qua thì chưa sang bước sau. Thời gian là ước lượng cho khoảng 10–11 tuần.

| Bước | Thời gian | Nội dung | Spec / issue | Điều kiện qua |
|---|---|---|---|---|
| 0. Nền kiểm soát | Tuần 1–2 | CI bắt buộc; harness trace và trần chi phí; adapter model; bộ eval v0; `/speckit-clarify` spec 001–007 | #40, 003, #36, #39 | PR không merge được khi test hỏng; eval chạy bằng một lệnh, có trace chi phí |
| 1. Hạ tầng và xử lý tài liệu | Tuần 2–4 | VM GCP; chọn model tự host; tải file, trích chữ, che PII, tách điều khoản; ingestion và truy xuất có `as_of` | #35, #36, 005, 002, 012 | Hợp đồng docx/PDF → danh sách điều khoản có chủ đề; PII đo được; rerank dưới 1 giây |
| 2. Tra soát số liệu | Tuần 4–5 | Rule engine cho lương tối thiểu, thử việc, trợ cấp, phạt vi phạm | 006 | Precision/recall trên lỗi số liệu của bộ cài lỗi |
| 3. Rà soát hợp đồng | Tuần 5–7 | Pipeline rà soát, checklist, bảng chủ đề → quy định, trích dẫn, entailment | 007, 004, #37, #38, #19 | Precision/recall cho thiếu nội dung, trái luật, xung đột; mọi cảnh báo có căn cứ; dưới khoảng 2 phút |
| 4. OCR, memory, kiểm tra hiệu lực | Tuần 7–9 | Ảnh scan, bộ nhớ người dùng, đọc vbpl.vn | 009, 010, 008 | CER đo được; memory không làm giảm recall; stale rate giảm trên bộ câu luật đã thay đổi |
| 5. Sinh hợp đồng | Tuần 9–10 | Sinh từ mẫu chính thức, qua pipeline rà soát | 011 | Đủ checklist; số giả thuyết trái luật còn lại đo được trên 10 yêu cầu |
| 6. Hoàn thiện | Tuần 10–11 | So sánh model tự host và OpenAI; báo cáo; demo | — | Báo cáo đánh giá đầy đủ |

**Dữ liệu chạy song song:** nhóm vấn đề dữ liệu lao động (#1, #3–#11) đang tạm gác, nhưng phải xử lý phần hiệu lực (#3 ngày giả, #8 văn bản hết hiệu lực) trước gate của bước 3. Dữ liệu hôn nhân và gia đình, đất đai do người crawl làm theo chuẩn crawl (Doc_for_v2, file 4) và spec 001.

## 8. Cách làm việc

- **Spec trước code** với spec-kit: specify → clarify → plan → tasks → analyze → implement. Spec trong `specs/NNN-ten/`.
- **Nhánh:** `main` chỉ nhận code làm trong IDE qua PR (có branch protection); `ide/NNN-ten` cho từng spec, làm trong `.worktrees/`; `ais/<ngày>-<tên>` cho code Google AI Studio, chỉ để tham khảo, không merge thẳng.
- **Agent:** Opus điều phối (medium mặc định, high cho plan, kiến trúc, logic pháp lý); agent con Sonnet làm task và review; Haiku tìm code, chạy test; Antigravity cho frontend và task song song. Cấu hình trong `.Agent/`.
- **Theo dõi:** mọi vấn đề là issue GitHub, có label mức (P0 chặn MVP hoặc sai pháp lý, P1 ảnh hưởng chất lượng, P2 nhỏ) và loại; issue cha #1 (dữ liệu), #14 (thiết kế), #15 (nợ từ bản trước).
- **Bàn giao:** cuối mỗi phiên chạy skill `handoff`: handoff nối chuỗi trong `docs/handoffs/`, rà soát từng issue đang mở, ghi đè `STATE.md`. Issue bị gác quá 3 handoff được gắn `stale` và phải lên lịch hoặc đóng.

## 9. Rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Kiến trúc trôi dần khi phát triển bằng agent | Spec và constitution là chuẩn; CI bắt buộc; reviewer trước merge; eval cho mọi thay đổi model/prompt |
| Model tự host yếu với tiếng Việt pháp lý | Chọn theo eval; cascade lên OpenAI khi độ tin cậy thấp |
| Không xin được quota GPU cho tài khoản mới | Xin sớm khoảng 2 tuần; dự phòng T4 hoặc tạm dùng OpenAI |
| Vượt ngân sách GCP | Cảnh báo ngân sách, tự tắt VM, spot khi phát triển |
| Dữ liệu lao động sai hiệu lực | Xử lý #3, #8 trước gate bước 3; bộ kiểm tra spec 001 chặn giá trị giả |
| Chưa có chuyên gia pháp lý xác nhận | Eval bằng hợp đồng tổng hợp có đáp án; kết quả luôn trình bày là giả thuyết cần luật sư xem |

## 10. Việc cần làm ngay

- Chủ dự án: chốt vai trò của ba thành viên; đăng ký GCP tài khoản A khi sẵn sàng dùng GPU, nâng cấp, bật cảnh báo ngân sách, xin quota L4 ở `us-central1` (#35).
- Agent: CI cho mọi PR (#40); harness và adapter model (spec 003, #36); bản đầu bộ eval hợp đồng tổng hợp (#39).
- Cả nhóm: sửa spec nháp; `/speckit-clarify` spec 001–007; quyết định #17, #18.
