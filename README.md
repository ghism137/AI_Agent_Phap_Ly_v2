# Trợ lý luật dân sự

Trợ lý AI tra cứu, rà soát và soạn hợp đồng theo pháp luật Việt Nam cho ba mảng luật dân sự thường gặp nhất:
**lao động**, **hôn nhân và gia đình**, **đất đai**. Mỗi khẳng định trong câu trả lời đều gắn với một Điều, Khoản cụ
thể của văn bản còn hiệu lực tại thời điểm được hỏi.

> **Chỉ mang tính tham khảo, không thay thế tư vấn của luật sư.** Dự án đang trong giai đoạn đặc tả và xây dựng; chưa
> dùng cho hồ sơ thật. Không nhập thông tin cá nhân hoặc tài liệu mật.

## Dự án giải quyết việc gì

- **Tra cứu có căn cứ** (đang chạy): trả lời kèm trích dẫn nguyên văn Điều/Khoản; không có căn cứ thì nói rõ, không đoán.
- **Câu hỏi tính tiền** (đang chạy, chưa tính tự động): hệ thống trả điều luật và công thức kèm trích dẫn, rồi thêm một câu
  cố định do code viết: người dùng tự áp số liệu của mình vào công thức. Mô hình ngôn ngữ không được tự tính ra số tiền.
- **Kiểm tra số liệu** (đặc tả [`specs/006-numeric-check`](specs/006-numeric-check/spec.md)): đối chiếu con số trong
  hợp đồng với quy định bắt buộc (lương tối thiểu, thời gian thử việc, trợ cấp, phạt vi phạm...).
- **Rà soát hợp đồng** (đặc tả): tải hợp đồng lên, đối chiếu từng điều khoản với quy định bắt buộc, chỉ ra điều khoản
  thiếu, trái luật hoặc bất lợi.
- **Tra theo thời điểm** (đặc tả): áp đúng văn bản có hiệu lực vào ngày ký hợp đồng hoặc ngày xảy ra sự việc.
- **Soạn hợp đồng** (đặc tả): dựng hợp đồng từ mẫu chính thức và dữ kiện người dùng cung cấp, kèm căn cứ cho từng
  điều khoản.

Phạm vi ưu tiên: hợp đồng lao động trước, sau đó thỏa thuận tài sản vợ chồng và các hợp đồng về quyền sử dụng đất.
Các văn bản thuộc mảng khác (Bộ luật Dân sự, Tố tụng dân sự, công chứng, thuế, nhà ở) chỉ được đưa vào khi chúng cần cho
ba lĩnh vực trên.

## Nguyên tắc thiết kế

1. **Mọi khẳng định có căn cứ.** Trích dẫn do code dựng từ mã đoạn luật, không do mô hình tự viết ra.
2. **Mô hình không tự tính.** Con số trong câu trả lời phải đến từ đoạn luật được truy xuất hoặc từ câu người dùng hỏi; việc tính toán tự động chỉ vào hệ thống khi có đặc tả và bộ đo riêng (bộ tính v1 đã gỡ, #52).
3. **Đúng thời điểm.** Mỗi đoạn luật có `valid_from`/`valid_to`; truy vấn lọc theo ngày áp dụng.
4. **Không sửa nguyên văn luật.** Chuẩn hóa ký tự làm ở bước xử lý, file gốc giữ nguyên.
5. **Dữ liệu sai thì chặn.** Văn bản thiếu nguồn chính thức hoặc metadata hiệu lực không được đưa vào hệ thống.
6. **Riêng tư mặc định.** Thông tin cá nhân trong tài liệu được che trước khi gọi bất kỳ dịch vụ bên ngoài nào.
7. **Đo trước, tối ưu sau.** Mọi thay đổi về truy xuất hay mô hình đều phải có số đo trên bộ câu kiểm thử.

Đầy đủ: [`.specify/memory/constitution.md`](.specify/memory/constitution.md).

## Dữ liệu

Văn bản chỉ lấy từ nguồn nhà nước: Cơ sở dữ liệu quốc gia về pháp luật (vbpl.vn), Hệ thống văn bản Chính phủ, Công báo
và cổng thông tin của cơ quan ban hành. Mỗi văn bản đi kèm metadata về số hiệu, cơ quan ban hành, ngày hiệu lực, tình
trạng hiệu lực, quan hệ sửa đổi/thay thế, đường dẫn nguồn và người kiểm tra. Chuẩn dữ liệu và bộ kiểm tra:
[`specs/001-data-contract`](specs/001-data-contract/spec.md).

Dữ liệu không nằm trong repo: đặt thư mục `Data/` cạnh thư mục repo (hoặc đặt biến `DATA_ROOT`), chia theo việc:
`danh_muc/` (danh mục văn bản cần tải), `nhap/` (file tải tay), `xu_ly/` (file trung gian), `van_ban/` (văn bản đã duyệt) và
`bieu_mau/` (biểu mẫu). Văn bản lao động tải đợt trước đang được đánh giá dùng/bỏ. Hôn nhân và gia đình, đất đai và các văn bản dùng chung
sẽ được bổ sung khi qua kiểm tra. Các vấn đề dữ liệu đã biết: [epic #1](https://github.com/ghism137/tro-ly-luat-dan-su/issues/1).

## Kiến trúc

```
Trình duyệt (React, fe/) ── SSE ──► FastAPI (be/api) ──► Agent LangGraph (be/agent)
                                        │
        Truy xuất (be/retrieval): Qdrant + BGE-M3 + reranker ◄──┤
        Validator (be/validator): số liệu, tên văn bản, Điều/Khoản ◄──┤
        LLM qua API tương thích OpenAI ◄──┘
```

## Cấu trúc repo

```
be/              backend Python: agent, API, truy xuất, validator, ingestion, eval, test
fe/              frontend React + Vite
specs/           đặc tả tính năng (spec-kit), mỗi tính năng một thư mục NNN-ten/
docs/handoffs/   nhật ký bàn giao từng phiên làm việc
docs/plan.md     kế hoạch tổng hợp: quyết định, hạ tầng, ngân sách, lộ trình
STATE.md         trạng thái hiện tại của dự án
.specify/        cấu hình spec-kit và constitution
.Agent/          cấu hình agent lập trình (skills, agents, rules)
```

## Chạy thử (Windows, PowerShell)

Yêu cầu: Python 3.12+, Node.js 20+, Docker Desktop, khoảng 8 GB RAM trống (mô hình embedding và reranker chạy CPU).

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install -r be\requirements.txt
cd fe; npm install; cd ..
docker compose up -d                                   # Qdrant
cd be
..\venv\Scripts\python.exe -m ingestion.indexer        # index Data/van_ban vào Qdrant
..\venv\Scripts\python.exe -m uvicorn api.main:app --port 8000
```

Frontend: `cd fe; npm run dev`, mở http://localhost:5173.

`be/.env` (không commit) cần `BASE_URL`, `API_KEY`, `MODEL` cho endpoint LLM tương thích OpenAI và `QDRANT_URL`. Mẫu
frontend: `fe/.env.example`.

Test offline (không gọi dịch vụ ngoài): `cd be; ..\venv\Scripts\python.exe -m unittest discover -s tests`.

## Cách phát triển

- **Đặc tả trước, code sau** với [spec-kit](https://github.com/github/spec-kit): `/speckit-specify` → `/speckit-clarify`
  → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`. Danh sách và thứ tự: [`specs/README.md`](specs/README.md).
- **Nhánh cho biết code từ đâu:** `main` chỉ nhận code làm trong IDE qua pull request; `ide/NNN-ten` cho từng tính
  năng; `ais/<ngày>-<tên>` cho code sinh từ Google AI Studio, chỉ dùng để tham khảo, không merge thẳng. Chi tiết:
  [`.Agent/rules/branching.md`](.Agent/rules/branching.md).
- **Bàn giao có liên kết:** cuối mỗi phiên ghi một handoff nối với handoff trước, xử lý từng vấn đề đang mở trong
  [GitHub Issues](https://github.com/ghism137/tro-ly-luat-dan-su/issues) và cập nhật [`STATE.md`](STATE.md).
