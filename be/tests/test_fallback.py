"""D43 offline tests: layer 1 (clarifying questions), layer 2 (closest-question lookup).
Fake LLM answering by system instruction / schema, mock retriever; no services."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent import fallback, planner
from agent.graph import AgentRunner
from rag.pipeline import RagPipeline
from rag.prompt import RESPONSE_SCHEMA

CHUNK = {"chunk_id": "c1", "content": "Điều 98. Tiền lương làm thêm giờ, làm việc vào ban đêm\n1. Nội dung điều luật.",
         "vector_score": 0.8, "rerank_score": 0.9,
         "metadata": {"doc_name": "Luật A", "article": "Điều 98", "source_file": "a.docx"}}
RAG = {"sufficient": True, "answer": "Theo Điều 98.", "evidence": [{"chunk_id": "c1", "quote": "Nội dung điều luật"}]}
UNGROUNDED = {**RAG, "answer": "Theo Điều 98, thời hạn là 230 ngày."}  # 230 is in no source: blocked
OFF = {"RELATED_LOOKUP": "0", "CLARIFY_LOOKUP": "0", "QU_ENABLED": "0"}


class FakeLLM:
    """Replies by what is asked: rewrite, RAG, related question, clarification."""

    def __init__(self, rag=(), related="", questions=(), fail=()):
        self.rag, self.related, self.questions, self.fail = list(rag), related, list(questions), fail
        self.calls = []

    def generate(self, prompt, *, system_instruction, schema, reasoning_effort=None):
        props = schema.get("properties", {})
        kind = ("rag" if schema is RESPONSE_SCHEMA else "plan" if schema is planner.SCHEMA
                else "rewrite" if "standalone" in props else "related" if system_instruction == fallback.RELATED_SYSTEM
                else "clarify")
        self.calls.append(kind)
        if kind in self.fail:
            raise RuntimeError("down")
        if kind == "rag":
            return self.rag.pop(0) if self.rag else UNGROUNDED
        return {"rewrite": {"standalone": True, "rewritten": ""}, "plan": {"steps": []},
                "related": {"query": self.related}, "clarify": {"questions": self.questions}}[kind]


def runner(llm):
    router, retriever = Mock(), Mock()
    router.route.return_value = {"intent": "legal_question", "domain": None, "confidence": 0.9}
    retriever.search.return_value = ([CHUNK], [CHUNK])
    return AgentRunner(RagPipeline(router, retriever, llm)), retriever


class LayerTwoTests(unittest.TestCase):
    def test_closest_question_is_looked_up_and_labelled(self):
        llm = FakeLLM(rag=[UNGROUNDED, RAG], related="Tiền lương làm thêm giờ được tính như thế nào?")
        agent, _ = runner(llm)
        with patch.dict(os.environ, {"QU_ENABLED": "0", "CLARIFY_LOOKUP": "1"}):
            out = agent.answer("Tính lương cho tôi")
        self.assertEqual(out["status"], "answered_related")
        self.assertIn(f'{fallback.RELATED_NOTE} "Tiền lương làm thêm giờ được tính như thế nào?"', out["answer"])
        self.assertNotIn("Chưa tìm thấy đủ căn cứ trong dữ liệu cho một phần", out["answer"])
        self.assertNotIn("clarify", [s["node"] for s in out["steps"]])  # grounded: no clarifying questions

    def test_a_related_question_that_adds_numbers_is_refused(self):
        q, why = fallback.related_query(FakeLLM(related="Làm thêm 4 giờ được bao nhiêu?"), "Tính lương cho tôi",
                                        ["Tính lương cho tôi"], [])
        self.assertEqual((q, why), (None, "added facts"))
        q, why = fallback.related_query(FakeLLM(fail=("related",)), "Tính lương", ["Tính lương"], [])
        self.assertEqual((q, why), (None, "llm RuntimeError"))

    def test_switches_off_keep_the_old_ending(self):
        llm = FakeLLM(related="Tiền lương làm thêm giờ được tính như thế nào?")
        agent, _ = runner(llm)
        with patch.dict(os.environ, OFF):
            out = agent.answer("Tính lương cho tôi")
        self.assertNotIn("Để tìm đúng căn cứ", out["answer"])
        self.assertNotIn("related", llm.calls)
        self.assertNotIn("clarify", llm.calls)
        self.assertEqual(out["steps"][-1]["node"], "final_check")


class LayerOneTests(unittest.TestCase):
    def test_nothing_grounded_gets_checked_questions_and_nearest_articles(self):
        questions = ["Bạn muốn tính lương làm thêm giờ hay lương thử việc?", "Mức phạt 5 triệu có đúng không?",
                     "không phải câu hỏi"]
        llm = FakeLLM(questions=questions)
        agent, _ = runner(llm)
        with patch.dict(os.environ, {"QU_ENABLED": "0"}):
            out = agent.answer("Tính lương cho tôi")
        self.assertTrue(out["answer"].startswith("Chưa đủ căn cứ"))  # the blocked lookup's own message stays first
        self.assertIn("Để tìm đúng căn cứ, bạn có thể nói rõ hơn:", out["answer"])
        self.assertEqual(out["clarify"]["questions"], [questions[0]])  # unbacked number and non-question dropped
        self.assertIn("Điều 98. Tiền lương làm thêm giờ, làm việc vào ban đêm", out["answer"])
        self.assertEqual(out["steps"][-1]["node"], "clarify")

    def test_llm_failure_falls_back_to_a_code_question(self):
        text, info = fallback.clarification(FakeLLM(fail=("clarify",)), "q", ["q"], [])
        self.assertEqual(info, {"questions": [fallback.FALLBACK_QUESTION], "nearest": []})
        self.assertNotIn("gần nhất", text)


if __name__ == "__main__":
    unittest.main()
