"""Offline checks for the LangGraph agent (fake LLM answering by schema, mock retriever; no services)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import agent.graph as agent_graph
import agent.nodes as agent_nodes
from agent import planner
from agent.graph import AgentRunner
from rag.pipeline import RagPipeline
from rag.prompt import CALC_INSTRUCTION, CALC_NOTICE, RESPONSE_SCHEMA

Q = "Lương giờ của tôi là 100.000 đồng, tôi làm thêm 2 giờ vào ngày thường, không làm ban đêm. Tiền làm thêm là bao nhiêu?"
CHUNK = {"chunk_id": "c1", "content": "Nội dung điều luật thử nghiệm.", "vector_score": 0.8, "rerank_score": 0.9,
         "metadata": {"doc_name": "Luật A", "article": "Điều 2", "source_file": "a.docx"}}
RAG = {"sufficient": True, "answer": "Theo Điều 2.", "evidence": [{"chunk_id": "c1", "quote": "Nội dung điều luật"}]}
BLOCKED = {**RAG, "answer": "Theo Điều 2, thời hạn là 230 ngày."}  # 230 is in no source: the validator blocks it
UNGROUNDED = {**RAG, "evidence": [{"chunk_id": "c1", "quote": "câu không có trong điều luật"}]}
MORE = " Mỗi năm được làm thêm tối đa bao nhiêu giờ?"  # a second ask: the planner runs
TWO_ASKS = {"steps": [{"action": "retrieve", "query": "Tiền làm thêm là bao nhiêu?"},
                      {"action": "retrieve", "query": "Mỗi năm làm thêm tối đa bao nhiêu giờ?"}]}


class FakeLLM:
    """Answers by the schema it is asked for; records the prompts and the order of call kinds."""

    def __init__(self, plan=(), rag=()):
        self.queues = {"plan": list(plan), "rag": list(rag)}
        self.calls, self.prompts = [], []

    def generate(self, prompt, *, system_instruction, schema, reasoning_effort=None):
        kind = "rag" if schema is RESPONSE_SCHEMA else "plan" if schema is planner.SCHEMA else \
            "rewrite" if "standalone" in schema.get("properties", {}) else "other"
        self.calls.append(kind)
        self.prompts.append(prompt)
        if kind == "rewrite":  # phase 1 follow-up rewrite: keep the user's message as it is
            return {"standalone": True, "rewritten": ""}
        return self.queues[kind].pop(0) if self.queues[kind] else {"steps": []}


def pipeline(llm, intent="legal_question"):
    router, retriever = Mock(), Mock()
    router.route.return_value = {"intent": intent, "domain": None, "confidence": 0.9}
    retriever.search.return_value = ([CHUNK], [CHUNK])
    return RagPipeline(router, retriever, llm)


class AgentTests(unittest.TestCase):
    @patch.dict("os.environ", {"QU_ENABLED": "0"})  # the trace of the old graph; QU's step is tested in test_query
    def test_single_lookup_matches_the_old_pipeline(self):
        old = pipeline(FakeLLM(rag=[RAG])).answer("Điều kiện là gì?")
        new = AgentRunner(pipeline(FakeLLM(rag=[RAG]))).answer("Điều kiện là gì?")
        for key in ("status", "answer", "citations"):
            self.assertEqual(new[key], old[key], key)
        self.assertEqual([s["node"] for s in new["steps"]], ["rewrite", "route", "split", "plan", "retrieve", "check",
                                                              "final_check"])
        self.assertNotIn("calculation", new)

    def test_graph_has_no_tool_or_ask_user_node(self):
        nodes = set(agent_graph.build_graph(pipeline(FakeLLM())).get_graph().nodes)
        self.assertFalse({"tool", "ask_user"} & nodes)
        self.assertTrue({"split", "plan", "execute", "final_check"} <= nodes)

    def test_calculation_question_is_looked_up_and_ends_with_the_fixed_notice_once(self):
        llm = FakeLLM(rag=[RAG])
        rag = pipeline(llm, intent="legal_tool")
        out = AgentRunner(rag).answer(Q, thread_id="t1")
        rag.retriever.search.assert_called_once()
        self.assertEqual((out["status"], out["calculation"], out["waiting_for_user"]), ("answered", True, False))
        self.assertEqual(out["answer"].count(CALC_NOTICE), 1)
        self.assertTrue(out["answer"].endswith(CALC_NOTICE))
        self.assertTrue(out["citations"])
        self.assertIn(CALC_INSTRUCTION, llm.prompts[-1])  # the LLM is told not to compute

    def test_notice_is_added_once_when_several_asks_are_looked_up(self):
        rag = pipeline(FakeLLM(plan=[TWO_ASKS], rag=[RAG, RAG]), intent="legal_tool")
        out = AgentRunner(rag).answer(Q + MORE)
        self.assertEqual(rag.retriever.search.call_count, 2)
        self.assertEqual(out["answer"].count(CALC_NOTICE), 1)
        self.assertTrue(out["calculation"])

    def test_only_the_calculation_ask_makes_the_notice(self):
        rag = pipeline(FakeLLM(plan=[TWO_ASKS], rag=[RAG, RAG]))
        rag.router.route.side_effect = lambda q: {"intent": "legal_tool" if q == "Tiền làm thêm là bao nhiêu?" else "legal_question",
                                                  "domain": None, "confidence": 0.9}
        out = AgentRunner(rag).answer("Điều kiện là gì? Tiền làm thêm là bao nhiêu?")
        self.assertEqual((out["calculation"], out["answer"].count(CALC_NOTICE)), (True, 1))
        plain = AgentRunner(pipeline(FakeLLM(rag=[RAG]))).answer("Điều kiện là gì?")
        self.assertNotIn(CALC_NOTICE, plain["answer"])

    def test_no_notice_without_a_grounded_answer(self):
        out = AgentRunner(pipeline(FakeLLM(rag=[UNGROUNDED, UNGROUNDED]), intent="legal_tool")).answer(Q)
        self.assertTrue(out["calculation"])
        self.assertNotIn(CALC_NOTICE, out["answer"])

    def test_multi_step_joins_each_grounded_lookup(self):
        rag = pipeline(FakeLLM(plan=[TWO_ASKS], rag=[RAG, RAG]))
        out = AgentRunner(rag).answer(Q + MORE)
        self.assertEqual(out["status"], "answered")
        self.assertIn('"Nội dung điều luật"', out["answer"])
        self.assertEqual(len(out["citations"]), 2)
        steps = {s["node"]: s["detail"] for s in out["steps"]}
        self.assertEqual(steps["plan"], "2 lookup(s)")
        self.assertEqual(rag.retriever.search.call_args[0][0], "Mỗi năm làm thêm tối đa bao nhiêu giờ?")

    def test_blocked_parts_never_reach_the_answer(self):
        def plan(n):
            return {"steps": [{"action": "retrieve", "query": f"ý {i}"} for i in range(n)]}
        cases = {  # D05: a blocked and a grounded lookup; all blocked: nothing joined, clarifying questions follow
            "D05": ("Điều kiện là gì và thủ tục ra sao?", FakeLLM(plan=[plan(3)], rag=[BLOCKED, RAG])),
            "all blocked": ("Điều kiện là gì và thủ tục ra sao?", FakeLLM(plan=[plan(2)], rag=[BLOCKED, UNGROUNDED, BLOCKED])),
        }
        outs = {name: AgentRunner(pipeline(llm)).answer(question) for name, (question, llm) in cases.items()}
        for name, out in outs.items():
            with self.subTest(name):
                self.assertNotIn("230", out["answer"])
                self.assertNotIn("Chưa đủ căn cứ trong dữ liệu đã truy xuất", out["answer"])
                self.assertNotIn("con số", out["answer"])
                self.assertLessEqual(out["answer"].count(agent_nodes.PART_MISSING), 1)
                nodes = [s["node"] for s in out["steps"]]  # only D43's self-checked clarify may follow final_check
                self.assertEqual(nodes[nodes.index("final_check") + 1:], ["clarify"] if name == "all blocked" else [])
        self.assertIn("Để tìm đúng căn cứ", outs["all blocked"]["answer"])
        self.assertIn('"Nội dung điều luật"', outs["D05"]["answer"])  # the one grounded lookup is kept

    def test_final_check_blocks_unchecked_numbers_in_the_joined_text(self):
        from rag.reflection import EVIDENCE_HEADER
        from validator.checks import validate_final
        joined = {"answer": "Theo Điều 2, mức phạt là 7 triệu đồng." + EVIDENCE_HEADER + '\n\n"Nội dung điều luật"',
                  "citations": [{"chunk_id": "c1", "article": "Điều 2"}], "status": "answered"}
        sources = {"c1": {"content": CHUNK["content"], "doc_name": "Luật A", "doc_title": "Luật A"}}
        out = validate_final(joined, sources, ["Điều kiện là gì?"], EVIDENCE_HEADER)
        self.assertEqual(out["status"], "validation_failed")
        self.assertNotIn("7", out["answer"])
        self.assertIn('"Nội dung điều luật"', out["answer"])  # verbatim quotes of valid citations stay (option c)
        ok = validate_final({**joined, "answer": joined["answer"].replace("7 triệu", "mức")}, sources, [], EVIDENCE_HEADER)
        self.assertEqual(ok["status"], "answered")

    def test_question_naming_a_missing_article_is_answered_by_code(self):
        rag = pipeline(FakeLLM(rag=[RAG]))
        rag.articles = {"VBPLHN2026": {str(n) for n in range(1, 221)}}
        out = AgentRunner(rag).answer("Theo Điều 999 Bộ luật Lao động thì người lao động được gì?")
        self.assertEqual(out["status"], "insufficient_context")
        self.assertIn("không có Điều 999 của Bộ luật Lao động 2019", out["answer"])
        self.assertIn("từ Điều 1 đến Điều 220", out["answer"])
        self.assertEqual([s["node"] for s in out["steps"]], ["rewrite", "route", "reference_check"])
        rag.retriever.search.assert_not_called()
        self.assertEqual(AgentRunner(rag).answer("Điều 112 Bộ luật Lao động quy định gì?")["status"], "answered")

    def test_timeout_and_step_limit_stop_cleanly(self):
        with patch.object(agent_graph, "TIMEOUT_S", -1):
            out = AgentRunner(pipeline(FakeLLM(rag=[RAG]))).answer("Điều kiện là gì?")
        self.assertIn("quá thời gian", out["answer"])
        with patch.object(agent_graph, "RECURSION_LIMIT", 3):
            out = AgentRunner(pipeline(FakeLLM(rag=[RAG]))).answer("Điều kiện là gì?")
        self.assertEqual(out["status"], "step_limit")

    def test_api_same_response_shape_with_and_without_the_graph(self):
        from api.main import ChatRequest, chat
        for runner in (pipeline(FakeLLM(rag=[RAG])), AgentRunner(pipeline(FakeLLM(rag=[RAG])))):
            with patch("api.main.get_pipeline", return_value=runner):
                out = chat(ChatRequest(message="Điều kiện là gì?", thread_id="conv-1"))
            self.assertEqual(set(out), {"answer", "sources", "status", "steps", "thread_id", "waiting_for_user",
                                        "calculation", "model", "form"})
            self.assertEqual(out["status"], "answered")
        self.assertEqual(out["thread_id"], "conv-1")  # the graph runner keeps the conversation id
        self.assertTrue(out["steps"])

    def test_sse_streams_steps_then_the_same_body_as_chat(self):
        import json
        from fastapi.testclient import TestClient
        from api.main import ChatRequest, app, chat

        def events(text):
            blocks = [b.split("\n") for b in text.strip().split("\n\n") if b.startswith("event:")]
            return [(lines[0][7:], json.loads(lines[1][6:])) for lines in blocks]
        body = {"message": "Tính tiền làm thêm giờ cho tôi.", "thread_id": "s1"}
        streamed = {}
        for name, make in (("graph", lambda: AgentRunner(pipeline(FakeLLM(rag=[RAG]), intent="legal_tool"))),
                           ("pipeline", lambda: pipeline(FakeLLM(rag=[RAG]), intent="legal_tool"))):
            with patch("api.main.get_pipeline", return_value=make()):
                got = streamed[name] = events(TestClient(app).post("/api/chat/stream", json=body).text)
            with patch("api.main.get_pipeline", return_value=make()):
                plain = chat(ChatRequest(**body))
            self.assertEqual(got[-1][0], "done")
            for key in ("answer", "status", "calculation", "waiting_for_user"):
                self.assertEqual(got[-1][1][key], plain[key], (name, key))
            self.assertTrue(plain["answer"].endswith(CALC_NOTICE))
        steps = [d for k, d in streamed["graph"] if k == "step"]
        self.assertIn({"phase": "start", "node": "plan", "detail": ""}, steps)
        self.assertIn("end", {s["phase"] for s in steps})
        self.assertEqual([k for k, _ in streamed["pipeline"]], ["done"])  # USE_GRAPH=0: nothing to stream
        broken = Mock()
        broken.stream.side_effect = RuntimeError("LLM down")
        with patch("api.main.get_pipeline", return_value=broken):
            got = events(TestClient(app).post("/api/chat/stream", json=body).text)
        self.assertEqual(got, [("error", {"status": 502, "message": "LLM down"})])

    def test_model_choice_uses_the_fallback_only_when_asked(self):
        from fastapi.testclient import TestClient
        from api.main import ChatRequest, app, chat
        main, fallback = FakeLLM(rag=[RAG]), FakeLLM(rag=[RAG])
        main.model, fallback.model = "gpt-5.6-sol", "openai/gpt-oss-20b"
        runner = AgentRunner(pipeline(main))
        with patch("api.main.get_pipeline", return_value=runner), patch.dict("api.main._state", {"groq": fallback}):
            used = [chat(ChatRequest(message="Điều kiện là gì?", model=m))["model"] for m in ("groq", "sol")]
            self.assertEqual(used, ["openai/gpt-oss-20b", "gpt-5.6-sol"])
            self.assertTrue(fallback.calls and main.calls)  # each answer came from the model that was picked
            self.assertIs(runner.llm, main)
            self.assertEqual(TestClient(app).post("/api/chat", json={"message": "x", "model": "gpt-4"}).status_code, 422)

    def test_multistep_eval_checks_the_notice_flag_with_the_graph_and_the_pipeline(self):
        import json
        from eval.run_eval import EVAL_DIR
        from eval.run_multistep import run_case
        cases = json.loads((EVAL_DIR / "golden_multistep.json").read_text(encoding="utf-8"))["cases"]
        self.assertTrue(all({"id", "question", "expect", "basis"} <= set(c) for c in cases))
        case = {"id": "X", "question": "Tính tiền làm thêm giờ cho tôi.",
                "expect": {"ask_back": False, "calculation": True, "status": "answered", "articles_all": ["Điều 2"]}}
        for runner in (AgentRunner(pipeline(FakeLLM(rag=[RAG]), "legal_tool")), pipeline(FakeLLM(rag=[RAG]), "legal_tool")):
            rec = run_case(runner, case)
            self.assertEqual(rec["statuses"], ["answered"])
            self.assertTrue(all(rec["checks"].values()), rec["checks"])

    def test_planner_runs_only_for_questions_with_several_asks(self):
        for q in ("Tôi làm thêm 2 giờ, lương giờ 50.000 đồng. Tôi được trả bao nhiêu, và mỗi năm được làm thêm tối đa bao nhiêu giờ?",
                  "Phải báo trước bao lâu, và khi nghỉ có được trợ cấp thôi việc không?",
                  "Đặt cọc là gì và tiền cọc được xử lý thế nào?", "Tôi nghỉ việc sau 6 năm, tôi được những gì?"):
            self.assertTrue(planner.needs_plan(q), q)
        for q in ("Tính tiền làm thêm giờ cho tôi với.", "Quyền và nghĩa vụ của người lao động là gì?",
                  "Người lao động và người sử dụng lao động thỏa thuận lương thử việc thế nào?"):
            self.assertFalse(planner.needs_plan(q), q)

    def test_chitchat_and_planner_validation(self):
        self.assertEqual(AgentRunner(pipeline(FakeLLM(), intent="chitchat")).answer("Chào bạn")["status"], "chitchat")
        steps, notes = planner.validate_plan({"steps": [{"action": "retrieve", "query": "a"}] * 2 +
                                              [{"action": "retrieve", "query": f"q{i}"} for i in range(5)]}, "Q")
        self.assertEqual(len(steps), 3)  # duplicates removed, capped at 3 lookups
        self.assertEqual(planner.validate_plan(None, "Q")[0], [{"action": "retrieve", "query": "Q"}])
        dropped = planner.validate_plan({"steps": [{"action": "tool", "query": None}, {"action": "retrieve_again", "query": "x"}]}, "Q")
        self.assertEqual(dropped[0], [{"action": "retrieve", "query": "Q"}])  # only code triggers retrieve_again


if __name__ == "__main__":
    unittest.main()
