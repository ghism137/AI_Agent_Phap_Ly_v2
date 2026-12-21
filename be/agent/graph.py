"""LangGraph wiring and the runner used by the API / eval (default; USE_GRAPH=0 turns it off, D28).

Flow: rewrite -> route -> (chitchat | understand [Phase QU] -> form_lookup | split -> plan -> execute* -> check
-> synthesize -> final_check [-> clarify]). A calculation question (route intent legal_tool) is looked up like any
other; final_check then adds the fixed "no automatic calculation" notice (rag.prompt.CALC_NOTICE). D43: check may add one closest-question lookup (retrieve_related); a final
answer with nothing grounded gets clarifying questions (clarify).
All branching is plain Python on the state; the LLM only fills steps that code then validates.
"""

from __future__ import annotations

import os
import time
import uuid
from collections.abc import Iterator
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.constants import END, START
from langgraph.errors import GraphRecursionError
from langgraph.graph import StateGraph

from agent.fallback import clarify_enabled
from agent.nodes import Nodes
from forms.detect import is_form_question
from agent.state import AgentState

RECURSION_LIMIT = 30  # ~2 graph steps per working step; the plan itself is capped at 4 working steps
TIMEOUT_S = float(os.getenv("AGENT_TIMEOUT_S", "900"))  # each lookup reranks on CPU (~100 s)


def forms_enabled() -> bool:
    """Part I switch, read on every question: FORMS_ENABLED=0 never calls the form node (behaviour of `before-forms`)."""
    return os.getenv("FORMS_ENABLED", "0") == "1"


def _after_route(state: AgentState) -> str:
    if state.get("final"):  # route answered already: the question names a Điều that does not exist
        return END
    if state["route"]["intent"] == "chitchat":
        return "chitchat"
    return "understand"


def _after_understand(state: AgentState) -> str:
    if state.get("final"):  # Phase QU: a topic the law data does not cover, answered by code
        return END
    u = state.get("understanding")
    form = u["form"]["form"] if u and u.get("form") else is_form_question(state["query"])  # QU off: keywords, as before
    return "form_lookup" if forms_enabled() and form else "split"


def _after_form(state: AgentState) -> str:
    return END if state.get("final") else "split"  # no form found: the law path answers, after the form note


def _after_plan(state: AgentState) -> str:
    return "execute" if state.get("plan") else "synthesize"


def _after_execute(state: AgentState) -> str:
    return "execute" if state["cursor"] < len(state["plan"]) and not state.get("timed_out") else "check"


def _after_check(state: AgentState) -> str:
    return "execute" if state["cursor"] < len(state["plan"]) else "synthesize"


def _after_final(state: AgentState) -> str:
    """D43 layer 1: a lookup ran, nothing answered the question (ungrounded, blocked, insufficient) -> clarifying questions."""
    answered = state["final"].get("status") in ("answered", "answered_related")
    if clarify_enabled() and state.get("parts") and not answered:
        return "clarify"
    return END


def build_graph(pipeline: Any, checkpointer: Any = None):
    nodes = Nodes(pipeline)
    g = StateGraph(AgentState)
    for name in ("rewrite", "route", "understand", "chitchat", "split", "plan", "execute", "check",
                 "synthesize", "final_check", "form_lookup", "clarify"):
        g.add_node(name, getattr(nodes, name))
    g.add_edge(START, "rewrite")
    g.add_edge("rewrite", "route")
    g.add_conditional_edges("route", _after_route, ["chitchat", "understand", END])
    g.add_conditional_edges("understand", _after_understand, ["split", "form_lookup", END])
    g.add_conditional_edges("form_lookup", _after_form, ["split", END])
    g.add_edge("split", "plan")
    g.add_edge("chitchat", END)
    g.add_conditional_edges("plan", _after_plan, ["execute", "synthesize"])
    g.add_conditional_edges("execute", _after_execute, ["execute", "check"])
    g.add_conditional_edges("check", _after_check, ["execute", "synthesize"])
    g.add_edge("synthesize", "final_check")
    g.add_conditional_edges("final_check", _after_final, ["clarify", END])
    g.add_edge("clarify", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


class AgentRunner:
    """Same call shape as RagPipeline.answer, plus thread_id (echoed back) and a `steps` trace."""

    def __init__(self, pipeline: Any, checkpointer: Any = None) -> None:
        self.pipeline = pipeline
        self.graph = build_graph(pipeline, checkpointer)

    @property
    def llm(self) -> Any:
        return self.pipeline.llm

    @llm.setter
    def llm(self, value: Any) -> None:  # eval swaps in its counting wrapper
        self.pipeline.llm = value

    def answer(self, question: str, history: list[dict[str, Any]] | None = None, thread_id: str | None = None,
               **filters: Any) -> dict[str, Any]:
        for _kind, data in self.stream(question, history, thread_id, **filters):
            pass
        return data  # the last event is always ("done", result)

    def stream(self, question: str, history: list[dict[str, Any]] | None = None, thread_id: str | None = None,
               **filters: Any) -> Iterator[tuple[str, dict[str, Any]]]:
        """("step", {"phase": "start"|"end", "node", "detail", ...}) as nodes run (Part E2, SSE), then ("done", result)."""
        thread_id = thread_id or str(uuid.uuid4())
        # Each question gets a fresh checkpoint thread so appended fields (parts, steps) never mix two questions.
        # shortcut: InMemorySaver grows with every question and vanishes on restart; Part D storage.
        checkpoint = f"{thread_id}:{uuid.uuid4().hex[:8]}"
        config = {"configurable": {"thread_id": checkpoint, "deadline": time.monotonic() + TIMEOUT_S},
                  "recursion_limit": RECURSION_LIMIT}
        payload = {"question": question, "history": history or [], "filters": filters,
                   "parts": [], "steps": [], "retried": False, "timed_out": False}
        try:
            for mode, chunk in self.graph.stream(payload, config, stream_mode=["tasks", "updates"]):
                if mode == "tasks" and "input" in chunk:  # a node starts
                    yield "step", {"phase": "start", "node": chunk["name"], "detail": _start_detail(chunk)}
                elif mode == "updates":
                    for update in chunk.values():
                        for step in (update.get("steps") or []) if isinstance(update, dict) else []:
                            yield "step", {"phase": "end", **step}
            state = self.graph.get_state(config).values
        except GraphRecursionError:
            state = self.graph.get_state(config).values
            state["final"] = {"status": "step_limit",
                              "answer": "Đã dừng vì vượt số bước cho phép; chưa đủ căn cứ để trả lời đầy đủ.",
                              "citations": []}
        # waiting_for_user stays in the body (always False) so older frontends keep working
        yield "done", {**state["final"], "steps": state.get("steps", []), "thread_id": thread_id,
                       "waiting_for_user": False}


def _start_detail(task: dict[str, Any]) -> str:
    """What a starting node works on, for the progress line: the sub-question of a lookup."""
    state = task.get("input") or {}
    if task["name"] == "execute" and state.get("cursor", 0) < len(state.get("plan") or []):
        return state["plan"][state["cursor"]]["query"]
    return ""
