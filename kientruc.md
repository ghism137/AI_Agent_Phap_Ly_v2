legal-ai/
│
├── be/
│   ├── agent/                 # đồ thị LangGraph: tách ý, tra cứu, gộp, kiểm lần cuối
│   ├── api/                   # FastAPI (SSE)
│   ├── data_paths.py          # đường dẫn dữ liệu (DATA_ROOT)
│   ├── embeddings/            # BGE-M3, reranker
│   ├── eval/                  # bộ câu kiểm thử và chỉ số
│   ├── forms/                 # biểu mẫu
│   ├── ingestion/             # đọc, phân tích, cắt đoạn văn bản luật
│   ├── llm/                   # client LLM tương thích OpenAI
│   ├── query/                 # hiểu câu hỏi
│   ├── rag/                   # reflection, pipeline, prompt
│   ├── retrieval/             # Qdrant, retriever, hybrid
│   ├── router/                # semantic_router: lĩnh vực, loại câu hỏi (kể cả câu tính tiền)
│   ├── validator/             # Legal Validator: số liệu, tên văn bản, Điều/Khoản
│   └── tests/
│
├── fe/                        # React + Vite
├── specs/                     # đặc tả từng tính năng
├── docker-compose.yml         # Qdrant
└── README.md

Câu hỏi tính tiền: router nhận ra (intent legal_tool), đi đường tra cứu như mọi câu hỏi; câu trả lời gồm điều luật,
công thức và trích dẫn, kèm câu cố định "Hệ thống chưa hỗ trợ tính tự động..." do code thêm vào cuối. Không có bộ
tính toán (rule engine v1 đã gỡ, #52).
