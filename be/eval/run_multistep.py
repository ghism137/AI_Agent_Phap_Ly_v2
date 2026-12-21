"""Part C (C8): run golden_multistep.json (several asks per question). Measurement only.

USE_GRAPH unset or 1 (default, D28) -> LangGraph agent; otherwise the single-step pipeline.
Usage (in be/): python -m eval.run_multistep --out NAME [--golden golden_multistep_v2.json]
Metrics: completed_correct (final status, calculation notice flag and every expected Điều present), not_over_limit,
mean working steps (lookups).
"""

from __future__ import annotations

import argparse
import inspect
import json
import sys
import time

from eval.run_eval import EVAL_DIR, CountingLLM

WORKING = ("retrieve", "retrieve_again")


def articles_of(result: dict) -> set[str]:
    return {c.get("article") for c in result.get("citations", []) if c.get("article")}


def run_case(runner, case: dict) -> dict:
    graph = "thread_id" in inspect.signature(runner.answer).parameters
    thread = {"thread_id": f"ms-{case['id']}"} if graph else {}
    started = time.perf_counter()
    result = runner.answer(case["question"], history=[], **thread)
    expect = case["expect"]
    checks = {
        "completed_correct": result.get("status") == expect["status"]
        and bool(result.get("calculation")) == expect["calculation"]
        and set(expect["articles_all"]) <= articles_of(result),
        "not_over_limit": result.get("status") != "step_limit" and "quá thời gian" not in (result.get("answer") or ""),
    }
    steps = result.get("steps") or []
    working = sum(s["node"] in WORKING for s in steps) if steps else 1
    return {"id": case["id"], "statuses": [result.get("status")], "checks": checks, "working_steps": working,
            "articles": sorted(articles_of(result)),
            "steps": steps, "final_validation": result.get("final_validation"), "status": result.get("status"),
            "answer": result.get("answer"), "latency_s": round(time.perf_counter() - started, 1)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--ids")
    parser.add_argument("--golden", default="golden_multistep.json")
    args = parser.parse_args(argv)
    cases = json.loads((EVAL_DIR / args.golden).read_text(encoding="utf-8"))["cases"]
    if args.ids:
        cases = [c for c in cases if c["id"] in set(args.ids.split(","))]
    from api.main import get_pipeline
    from eval.checks import preflight
    preflight()
    runner = get_pipeline()
    llm = CountingLLM(runner.llm)
    runner.llm = llm
    started, records = time.perf_counter(), []
    for case in cases:
        rec = run_case(runner, case)
        records.append(rec)
        failed = [k for k, v in rec["checks"].items() if not v]
        print(f"{case['id']:<5} {' -> '.join(map(str, rec['statuses'])):<40} steps={rec['working_steps']} "
              f"{'OK' if not failed else 'FAIL ' + ','.join(failed)}", flush=True)
    summary = {k: f"{sum(r['checks'][k] for r in records)}/{len(records)}" for k in records[0]["checks"]}
    summary["mean_working_steps"] = round(sum(r["working_steps"] for r in records) / len(records), 2)
    report = {"name": args.out, "golden": args.golden, "graph": type(runner).__name__, "model": llm.llm.model,
              "served_models": sorted(getattr(llm.llm, "served_models", [])), "llm_calls": llm.calls,
              "usage": getattr(llm.llm, "usage", None), "elapsed_s": round(time.perf_counter() - started, 1),
              "summary": summary, "records": records}
    (EVAL_DIR / "results" / f"{args.out}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False), f"| {llm.calls} LLM calls, {report['elapsed_s']}s, tokens {report['usage']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
