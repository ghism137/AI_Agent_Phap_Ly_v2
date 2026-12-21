"""Graph nodes. Each wraps existing pipeline code (phases 1-3); none writes legal text or numbers of its own."""

from __future__ import annotations

import time
from typing import Any

from langgraph.config import get_config

from agent import planner
from agent.fallback import RELATED_NOTE, clarification, related_enabled, related_query
from agent.state import AgentState
from rag.pipeline import add_calc_notice
from rag.prompt import INSUFFICIENT, build_prompt
from rag.reflection import EVIDENCE_HEADER, clean_history, reflect_question, reflect_route, rewrite_followup
from rag.doc_names import display_name
from validator.checks import unknown_articles, validate_final, validate_form

GREETING = "Xin chào! Bạn muốn tra cứu vấn đề pháp luật nào?"
PART_MISSING = "Chưa tìm thấy đủ căn cứ trong dữ liệu cho một phần câu hỏi."
TIMED_OUT = "Đã dừng tra cứu thêm vì quá thời gian cho phép; câu trả lời chỉ gồm các phần đã có."


def _step(node: str, detail: str, started: float) -> dict[str, list[dict]]:
    return {"steps": [{"node": node, "detail": detail, "latency_s": round(time.perf_counter() - started, 2)}]}


def _over_deadline() -> bool:
    deadline = (get_config().get("configurable") or {}).get("deadline")
    return deadline is not None and time.monotonic() > deadline


class Nodes:
    """Bound to one RagPipeline; reads pipeline.llm at call time so eval's counting wrapper is used."""

    def __init__(self, pipeline: Any) -> None:
        self.p = pipeline

    def _base(self, state: AgentState) -> dict[str, Any]:
        return {"query": state["query"], "route": state["route"], "original_question": state["question"],
                "rewrite": state["rewrite"]}

    def rewrite(self, state: AgentState) -> dict:
        started = time.perf_counter()
        rewrite = rewrite_followup(reflect_question(state["question"]), state.get("history"), self.p.llm)
        return {"query": rewrite["question"], "rewrite": rewrite,
                **_step("rewrite", rewrite["status"], started)}

    def route(self, state: AgentState) -> dict:
        started = time.perf_counter()
        route = reflect_route(self.p.router.route(state["query"]))
        from agent.graph import forms_enabled
        from forms.detect import is_form_question
        if forms_enabled() and is_form_question(state["query"]):
            route = {**route, "intent": "legal_question"}
        step = _step("route", route["intent"], started)
        articles = getattr(self.p, "articles", None)  # {doc_name: Điều numbers}, read from the index at startup
        missing = [] if route["intent"] == "chitchat" else unknown_articles(state["query"], articles)
        if not missing:
            return {"route": route, **step}
        # The question names a Điều that does not exist: say so instead of answering another article (post-final fix)
        final = {**self._base({**state, "route": route}), "answer": _no_such_article(missing, articles), "citations": [],
                 "status": "insufficient_context"}
        detail = "; ".join(f"Điều {n} không có" for n, _ in missing)
        return {"route": route, "final": final, "steps": [*step["steps"], {"node": "reference_check", "detail": detail,
                                                                           "latency_s": 0.0}]}

    def understand(self, state: AgentState) -> dict:
        """Phase QU (QU_ENABLED): form intent (Q3), missing topic (Q4), legal terms and direct references for the trace.
        Switch off: no state change and no step, so the trace is the one of tag `before-qu`."""
        from query import qu_enabled
        if not qu_enabled():
            return {}
        from agent.graph import forms_enabled
        from query.understand import describe, understand
        started = time.perf_counter()
        u = understand(state["query"], self.p, forms_enabled())
        step = _step("understand", describe(u), started)
        if u["answer"]:  # a topic the law data does not cover: say so now instead of a lookup that cannot ground it
            final = {**self._base(state), "answer": u["answer"], "citations": [], "status": "insufficient_context"}
            return {"understanding": u, "final": final, **step}
        return {"understanding": u, **step}

    def chitchat(self, state: AgentState) -> dict:
        return {"final": {**self._base(state), "answer": GREETING, "citations": [], "status": "chitchat"}}

    def split(self, state: AgentState) -> dict:
        """Several asks (detected by code): the planner writes one sub-question per ask. One ask: the query itself."""
        started = time.perf_counter()
        if not planner.needs_plan(state["query"]):  # no LLM call (D25 e1)
            return {"asks": [state["query"]], **_step("split", "one question", started)}
        try:
            raw = self.p.llm.generate(planner.build_prompt(state["query"]),
                                      system_instruction=planner.SYSTEM, schema=planner.SCHEMA, reasoning_effort="none")
        except RuntimeError as exc:  # planner down: the whole question is one ask, as in the single-step pipeline
            raw = {"error": str(exc)}
        steps, notes = planner.validate_plan(raw, state["query"])
        return {"asks": [s["query"] for s in steps], **_step("split", "; ".join([f"{len(steps)} ask(s)", *notes]), started)}

    def plan(self, state: AgentState) -> dict:
        """Code only: every ask is looked up."""
        started = time.perf_counter()
        steps = [{"action": "retrieve", "query": a} for a in state["asks"]]
        return {"plan": steps, "cursor": 0, **_step("plan", f"{len(steps)} lookup(s)", started)}

    def execute(self, state: AgentState) -> dict:
        started = time.perf_counter()
        if _over_deadline():
            return {"timed_out": True, "cursor": len(state["plan"]), **_step("execute", "timeout", started)}
        step = state["plan"][state["cursor"]]
        calculation = self._calculation(state, step["query"])
        part = self.p.answer_with_rag(step["query"], reflect_question(state["question"]), state.get("history"),
                                      self._base(state), state["route"], calculation=calculation,
                                      **(state.get("filters") or {}))
        part = {**part, "subquery": step["query"], **({"calculation": True} if calculation else {})}
        if step["action"] == "retrieve_related":  # D43 layer 2: answers the closest question, said so in the answer
            part["related"] = True
        detail = f"{part['status']} ({len(part.get('citations', []))} citation(s))"
        if state.get("understanding"):  # Phase QU: how the chunks were found (direct article, dense, multi-query)
            detail += f" · {getattr(self.p.retriever, 'last_route', 'dense')}"
        return {"parts": [part], "cursor": state["cursor"] + 1, **_step(step["action"], detail, started)}

    def _calculation(self, state: AgentState, query: str) -> bool:
        """A calculation ask: the question's route says so, or (several asks) the route of that one ask."""
        if state["route"]["intent"] == "legal_tool":
            return True
        if len(state.get("asks") or []) < 2 or query not in state["asks"]:
            return False
        return reflect_route(self.p.router.route(query))["intent"] == "legal_tool"

    def check(self, state: AgentState) -> dict:
        """Nothing grounded yet: one retrieve_again with the whole question, then (D43 layer 2) one
        lookup of the closest searchable question."""
        nothing = not any(p["status"] == "answered" for p in state.get("parts", []))
        stuck = nothing and not state.get("timed_out")
        if stuck and not state.get("retried") and all(p.get("subquery") != state["query"] for p in state.get("parts", [])):
            plan = [*state["plan"], {"action": "retrieve_again", "query": state["query"]}]
            return {"plan": plan, "retried": True, "steps": [{"node": "check", "detail": "retrieve_again", "latency_s": 0.0}]}
        if stuck and related_enabled() and not state.get("related_tried"):
            started = time.perf_counter()
            query, why = related_query(self.p.llm, state["query"], self._users(state), state.get("parts", []))
            if query:
                plan = [*state["plan"], {"action": "retrieve_related", "query": query}]
                return {"plan": plan, "related_tried": True, **_step("check", f"retrieve_related: {query}", started)}
            return {"related_tried": True, **_step("check", f"no related question ({why})", started)}
        return {"steps": [{"node": "check", "detail": "done", "latency_s": 0.0}]}

    def clarify(self, state: AgentState) -> dict:
        """D43 layer 1: nothing grounded at the end -> clarifying questions and the nearest articles found."""
        started = time.perf_counter()
        text, info = clarification(self.p.llm, state["query"], self._users(state), state.get("parts", []))
        final = {**state["final"], "answer": f"{state['final']['answer']}\n\n{text}", "clarify": info}
        return {"final": final, **_step("clarify", f"{len(info['questions'])} question(s), "
                                                   f"{len(info['nearest'])} nearest article(s)", started)}

    def _users(self, state: AgentState) -> list[str]:
        """Everything the user wrote in this conversation (the corpus an LLM sentence may draw numbers from)."""
        users = [m["content"] for m in clean_history(state.get("history")) if m["role"] == "user"]
        return users + [reflect_question(state["question"])]

    def synthesize(self, state: AgentState) -> dict:
        """Join already-validated parts by code (no LLM): each grounded lookup in turn."""
        parts = state.get("parts", [])
        if len(parts) == 1 and not state.get("timed_out"):
            final = parts[0]  # identical to the single-step pipeline
        else:
            final = _combine(parts, self._base(state), state.get("timed_out", False))
        return {"final": {**final, "plan": state.get("plan", [])}}

    def final_check(self, state: AgentState) -> dict:
        """Last step: the joined text is validated again; nothing unchecked or blocked reaches the user (fix a)."""
        started = time.perf_counter()
        sources: dict[str, dict] = {}
        for part in state.get("parts", []):
            sources.update(build_prompt("", part.get("top_5_after_rerank", []))[1])
        final = validate_final(state["final"], sources, self._users(state), EVIDENCE_HEADER)
        detail = "ok" if final["final_validation"]["ok"] else "blocked"
        if any(p.get("calculation") for p in state.get("parts", [])):  # fixed notice, after validation, once
            final = add_calc_notice(final)
        if state.get("form_note"):  # written by code, said after validation so its form number is not checked as law
            final = {**final, "answer": f"{state['form_note']}\n\n{final['answer']}"}
        return {"final": final, **_step("final_check", detail, started)}

    def form_lookup(self, state: AgentState) -> dict:
        """Part I (behind FORMS_ENABLED): a form question answered by code from `legal_forms`; refusal for "điền giúp",
        "not supported" for appendices; no form found -> a note, then the law path as before (FORM-MAP condition 6)."""
        from forms.answer import answer_for, doc_name
        started = time.perf_counter()
        index = getattr(self.p, "forms", None)
        from forms.catalog import enabled
        if index is None and not enabled():
            return {"form_note": "Chưa tải được dữ liệu biểu mẫu; trả lời theo dữ liệu luật.",
                    **_step("form_lookup", "no form index", started)}
        form = (state.get("understanding") or {}).get("form") or {}
        found = answer_for(form.get("normalized") or state["query"], index)  # Q3 spelling fix, when the LLM gave one
        if found["kind"] == "not_found" and not found.get("phase8"):
            return {"form_note": found["answer"], **_step("form_lookup", "not_found → law path", started)}
        names = [item.get("doc") or doc_name(index.forms[item["key"]])
                 for item in (found.get("form") or {}).get("items", [])]
        final = validate_form({**self._base(state), "answer": found["answer"], "citations": [],
                               "status": f"form_{found['kind']}", "form": found.get("form")}, found["contents"], names)
        return {"final": final, **_step("form_lookup", found["kind"], started)}


def _no_such_article(missing: list[tuple[str, list[str]]], articles: dict[str, set[str]]) -> str:
    """Written by code from the index: which Điều is missing and, for a named document, the range it does have."""
    lines = []
    for number, docs in missing:
        if len(docs) == 1:
            have = sorted(int(n) for n in articles[docs[0]] if n.isdigit())
            lines.append(f"Dữ liệu không có Điều {number} của {display_name(docs[0])} (văn bản này trong dữ liệu có từ "
                         f"Điều {have[0]} đến Điều {have[-1]}).")
        else:
            lines.append(f"Không tìm thấy Điều {number} trong các văn bản của dữ liệu.")
    return " ".join(lines) + " Bạn kiểm tra lại số điều, hoặc hỏi theo nội dung cần tra cứu."


def _combine(parts: list[dict], base: dict, timed_out: bool) -> dict:
    sections, evidence, citations, top5, seen, missing = [], [], [], [], set(), False
    for part in parts:
        if part["status"] == "answered":
            explanation, _, block = part["answer"].partition(EVIDENCE_HEADER)
            if part.get("related"):  # D43 layer 2: never presented as the answer to the user's own question
                explanation = f"{RELATED_NOTE} \"{part['subquery']}\":\n{explanation.strip()}"
            sections.append(explanation.strip())
            evidence.append(block.strip())
            citations += part["citations"]
        else:  # blocked or ungrounded: none of its text (not even the validator's note) is joined (fix a, D01)
            missing = True
        for chunk in part.get("top_5_after_rerank", []):
            if chunk.get("chunk_id") not in seen:
                seen.add(chunk.get("chunk_id"))
                top5.append(chunk)
    answered = [p for p in parts if p["status"] == "answered"]
    only_related = bool(answered) and all(p.get("related") for p in answered)
    if not citations:
        sections.append(INSUFFICIENT)
    elif missing and not only_related:  # the related note already says the question itself was not grounded
        sections.append(PART_MISSING)  # said once however many parts failed (D05)
    if timed_out:
        sections.append(TIMED_OUT)
    status = "answered" if citations else (parts[0]["status"] if parts else "insufficient_context")
    if status == "answered" and only_related:
        status = "answered_related"  # grounded, but for the closest question, not the user's
    answer = "\n\n".join(s for s in sections if s) + (EVIDENCE_HEADER + "\n\n" + "\n\n".join(evidence) if evidence else "")
    result = {**base, "answer": answer, "citations": citations, "status": status, "top_5_after_rerank": top5}
    result["parts"] = [{"subquery": p.get("subquery"), "status": p["status"]} for p in parts]
    return result
