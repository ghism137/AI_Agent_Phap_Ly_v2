"""Reflection (+ follow-up rewrite) -> routing -> Qdrant Top 20 -> rerank Top 5 -> grounded LLM answer (-> fixed notice
for calculation questions: the system gives the articles and formula, it does not compute)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from validator.checks import validate_rag
from rag.prompt import CALC_NOTICE, INSUFFICIENT, RESPONSE_SCHEMA, SYSTEM_INSTRUCTION, build_prompt, render_answer
from rag.reflection import EVIDENCE_HEADER, clean_history, reflect_question, reflect_route, retrieve_with_reflection, rewrite_followup


def add_calc_notice(result: dict[str, Any]) -> dict[str, Any]:
    """Written by code after validation (so the validator never sees it); only below a grounded, cited answer, once."""
    result = {**result, "calculation": True}
    if result.get("status") in ("answered", "answered_related") and result.get("citations") \
            and CALC_NOTICE not in result["answer"]:
        result["answer"] = f"{result['answer']}\n\n{CALC_NOTICE}"
    return result


class RagPipeline:
    def __init__(self, router: Any, retriever: Any, llm: Any) -> None:
        self.router, self.retriever, self.llm = router, retriever, llm

    def answer(self, question: str, history: list[dict[str, Any]] | None = None, **filters: Any) -> dict[str, Any]:
        rewrite = rewrite_followup(reflect_question(question), history, self.llm)
        query = rewrite["question"]
        route = reflect_route(self.router.route(query))
        base = {"query": query, "route": route, "original_question": question, "rewrite": rewrite}
        if route["intent"] == "chitchat":
            return {**base, "answer": "Xin chào! Bạn muốn tra cứu vấn đề pháp luật nào?",
                    "citations": [], "status": "chitchat"}
        calculation = route["intent"] == "legal_tool"  # no calculator: looked up like any question, plus a fixed notice
        result = self.answer_with_rag(query, question, history, base, route, calculation=calculation, **filters)
        return add_calc_notice(result) if calculation else result

    def answer_with_rag(self, query: str, question: str, history: Any, base: dict, route: dict,
                        calculation: bool = False, **filters: Any) -> dict[str, Any]:
        """Qdrant Top 20 -> rerank Top 5 -> grounded LLM answer -> validator, for one (sub-)question."""
        retrieved = retrieve_with_reflection(query, self.router, self.retriever, route=route, **filters)
        base = {**base, **retrieved}
        prompt, sources = build_prompt(query, retrieved["top_5_after_rerank"], calculation)
        base["context_chunk_ids"] = list(sources)
        base["excluded_context"] = [
            {"chunk_id": item.get("chunk_id"),
             "reason": "Thiếu chunk_id, nội dung, tên văn bản, Điều hoặc nguồn để trích dẫn."}
            for item in retrieved["top_5_after_rerank"][:5]
            if item.get("chunk_id") not in sources
        ]
        if not sources:
            return {**base, "answer": INSUFFICIENT, "citations": [], "status": "insufficient_context"}
        response = self.llm.generate(prompt, system_instruction=SYSTEM_INSTRUCTION, schema=RESPONSE_SCHEMA)
        user_texts = [m["content"] for m in clean_history(history) if m["role"] == "user"] + [reflect_question(question)]
        return validate_rag({**base, **render_answer(response, sources)}, sources, user_texts, EVIDENCE_HEADER)


def main(argv: list[str] | None = None) -> int:
    from embeddings.bge_m3 import BgeM3Embedder
    from embeddings.bge_reranker import CrossEncoderReranker
    from llm.openai_compat import OpenAICompatClient
    from retrieval.qdrant_store import QdrantStore
    from retrieval.retriever import RerankingRetriever, Retriever
    from router.semantic_router import DOMAINS, SemanticRouter

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?")
    parser.add_argument("--collection", default="legal_chunks")
    parser.add_argument("--domain", choices=DOMAINS)
    parser.add_argument("--doc-type")
    parser.add_argument("--year", type=int)
    parser.add_argument("--status")
    parser.add_argument("--json", action="store_true", help="Include route, Top 20, Top 5 and citations")
    args = parser.parse_args(argv)
    question = args.question if args.question is not None else input("Câu hỏi: ")
    llm = store = None
    try:
        reflect_question(question)
        llm = OpenAICompatClient()  # Fail early on missing .env, before loading embedding models.
        embedder = BgeM3Embedder()
        store = QdrantStore(collection_name=args.collection)
        retriever = RerankingRetriever(Retriever(embedder, store), CrossEncoderReranker())
        result = RagPipeline(SemanticRouter(embedder), retriever, llm).answer(
            question, domain=args.domain, doc_type=args.doc_type, year=args.year, status=args.status,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else result["answer"])
        return 0
    except (ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    finally:
        if llm is not None:
            llm.close()
        if store is not None:
            store.client.close()


if __name__ == "__main__":
    raise SystemExit(main())
