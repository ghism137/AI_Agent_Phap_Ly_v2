# Đánh giá agent LangGraph cho quy trình v2 (22/12/2026)

Câu hỏi: agent LangGraph hiện có (`be/agent/`) đủ cho quy trình v2 hay phải viết lại? Căn cứ: `docs/plan.md` mục 1, 4
(UC1–UC7, hai luồng dùng chung một lõi), quyết định #37 và spec 004–010.

## Hiện có

`be/agent/graph.py`: rewrite → route → (chitchat | understand → form_lookup | split → plan → execute* → check →
synthesize → final_check → clarify). Rẽ nhánh bằng code trên state; LLM chỉ điền bước, code kiểm. Có giới hạn bước
(`RECURSION_LIMIT`), hạn thời gian (`AGENT_TIMEOUT_S`), trace từng bước qua SSE, `USE_GRAPH=0` quay về pipeline một bước;
test offline trong `be/tests/test_agent.py`, `test_fallback.py`.

## Kết luận

**Giữ khung, mở rộng; không viết lại.** Khung đúng nguyên tắc "code điều khiển, LLM điền" và đã có hạ tầng trace,
timeout, stream. Luồng rà soát hợp đồng không đưa vào đồ thị này.

| Luồng | Hướng |
|---|---|
| Chat (UC1, UC7) | Giữ `be/agent/`, thêm nút và công cụ như bảng dưới |
| Rà soát, sinh hợp đồng (UC2–UC5) | Pipeline Python riêng, bước cố định, điều khoản chạy song song; dùng chung truy xuất, validator, dựng trích dẫn với chat (#37). Không dùng LangGraph trừ khi đo thấy cần |

## Thiếu so với v2

| Việc | Spec / issue | Thay đổi trong đồ thị |
|---|---|---|
| Xác định `as_of` trước khi truy xuất | constitution III, spec 002 FR-004 | Nút mới sau `rewrite`; `as_of` vào state, truyền xuống retriever |
| Lọc theo ba lĩnh vực | #18 | Sửa `route` sau khi chốt lọc cứng hay mềm |
| Câu hỏi cần tính | spec 006 | Thay thông báo cố định `CALC_NOTICE` bằng công cụ tính (rule engine, `Decimal`) |
| Kiểm tra hiệu lực văn bản được trích | spec 008, #21 | Nút sau `synthesize`, đọc cache theo `doc_id` |
| Trích dẫn do code dựng từ `chunk_id` | spec 004 | Sửa `synthesize`/`final_check` |
| Hỏi trên tài liệu đã tải vào phiên | spec 005 | Công cụ đọc danh sách điều khoản của phiên; nội dung bọc thẻ dữ liệu |
| Memory | spec 010 | Đọc ở đầu luồng, ghi khi người dùng xác nhận |
| Checkpoint bền | spec 010 FR-005 | `InMemorySaver` → SQLite |
| Collection v2 | spec 002 | Retriever đọc `legal_chunks_v2` sau công tắc |

Cân nhắc bỏ hoặc gộp, quyết theo eval: bộ tách ý bằng regex trong `planner.py` (`needs_plan`); nút `understand`
(tắt mặc định, `QU_ENABLED`).

## Có cần dữ liệu mới không

- Không cần cho khung: nút, công cụ, state, test offline với retriever giả hoặc collection v1 `legal_chunks`.
- Cần cho số đo: lọc `as_of`, trích dẫn v2, kiểm tra hiệu lực chỉ đo được khi có `legal_chunks_v2` từ dữ liệu đã duyệt.
- Model: phát triển bằng OpenAI qua adapter; model tự host chờ GCP (#35).
