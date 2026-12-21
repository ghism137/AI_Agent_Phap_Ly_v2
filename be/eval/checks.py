"""Before an eval run: refuse to start without the services it needs."""

from __future__ import annotations


def preflight() -> None:
    """Stop with a clear message instead of recording a run full of connection errors."""
    try:
        from api.main import COLLECTION, get_store
        points = get_store().client.get_collection(COLLECTION).points_count or 0
    except Exception as exc:
        raise SystemExit(f"Dừng: không kết nối được Qdrant ({type(exc).__name__}). Mở Docker Desktop rồi chạy "
                         "`docker start legal-qdrant`.") from None
    if points == 0:
        raise SystemExit(f"Dừng: collection {COLLECTION} trong Qdrant không có điểm nào; cần index dữ liệu.")
    try:
        from llm.openai_compat import OpenAICompatClient
        OpenAICompatClient().close()
    except ValueError as exc:
        raise SystemExit(f"Dừng: cấu hình LLM chưa hợp lệ: {exc}") from None
