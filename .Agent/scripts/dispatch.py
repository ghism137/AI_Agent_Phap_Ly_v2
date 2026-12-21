"""Dispatch one task card to an Antigravity (agy) worker, headless, and file its report.

Ported from the vi-tinh project (.agents/dispatch.py). Used by the orchestrator (docs: .Agent/rules/model-routing.md):
    python .Agent/scripts/dispatch.py --usage
    python .Agent/scripts/dispatch.py <worktree-name> <card.md> --role audit [--dry-run]
    python .Agent/scripts/dispatch.py <worktree-name> <card.md> --model <id> [--fallback a,b] [--resume <conversation_id>]
        [--add-dir <dir>]... [--write-allow <dir>]... [--timeout 45m]

--add-dir gives the worker a folder outside the repo (e.g. Data/); --write-allow lists the only folders outside the
repo the worker may write to (read by .Agent/scripts/agy_gate.py from <worktree>/.handoff/gate_allow.json).

--role picks the first model in .Agent/agy/model_chains.json whose quota pool (from `agy usage`) is
above the thresholds, and moves down the chain if a run fails on quota. Exit 3 + status
USE_CLAUDE_PRO_SUBAGENT / STOP_DEFER_TO_OPUS / ALL_POOLS_EXHAUSTED means: not runnable via agy.

The worker runs inside .worktrees/<worktree-name> (gated by .Agent/scripts/agy_gate.py through .Agent/hooks.json,
seen by Antigravity as .agents/), must answer with the schema in .Agent/agy/report.schema.json, and the raw result is
saved to .handoff/inbox/<card-stem>.<UTC timestamp>.json in the main checkout. Prints the report JSON to stdout.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # checkout that holds this script


def main_checkout() -> Path:
    """Main checkout (holds .worktrees/), also when this script runs from a worktree."""
    out = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         capture_output=True, text=True, encoding="utf-8")
    return Path(out.stdout.strip()).parent if out.returncode == 0 else ROOT


MAIN = main_checkout()
AGY = Path.home() / ".gemini" / "bin" / "agy.exe"
SCHEMA = ROOT / ".Agent" / "agy" / "report.schema.json"
INBOX = MAIN / ".handoff" / "inbox"


GATE_LOG = MAIN / ".handoff" / "gate.log"
MAX_RETRIES = 2
SHELL_RULES = (
    "QUY TẮC SHELL (headless, lệnh ngoài danh sách bị từ chối và làm dừng lượt chạy): "
    "mỗi lần chỉ chạy MỘT lệnh, không ghép bằng ; && | và không dùng if/{ }/>/$(). "
    "Lệnh được phép: `cd <dir>`, `python -m unittest ...`, "
    "`git status|diff|log|show|add|commit|rev-parse|ls-files ...`, "
    "`Get-ChildItem|Get-Content|Select-String|Test-Path ...`. "
    "Đọc/liệt kê/tìm file thì ưu tiên công cụ file có sẵn thay vì shell. "
    "Chỉ ghi vào thư mục card cho phép; không xoá, di chuyển hay đổi tên file. "
    "Không push, không cài package, không xoá branch."
)


def run_agy(prompt: str, model: str, timeout: str, wt: Path, resume: str | None, add_dirs: list[str] = ()):
    cmd = [str(AGY), "-p", prompt, "--model", model, "--mode", "auto",
           "--output-format", "json", "--json-schema", str(SCHEMA), "--print-timeout", timeout]
    for d in add_dirs:
        cmd += ["--add-dir", d]
    if resume:
        cmd += ["--conversation", resume]
    proc = subprocess.run(cmd, cwd=wt, capture_output=True, text=True, encoding="utf-8")
    raw = proc.stdout.strip()
    start = raw.find('{"conversation_id"')
    if start < 0:
        start = raw.find("{")
    try:
        result = json.loads(raw[start:]) if start >= 0 else {"status": "NO_JSON", "_raw": raw[-2000:]}
    except json.JSONDecodeError:
        result = {"status": "BAD_JSON", "_raw": raw[-2000:]}
    return result, proc


def blocked_commands(conversation_id: str) -> str:
    """Commands the gate did not auto-approve in this conversation (from .handoff/gate.log)."""
    if not GATE_LOG.is_file():
        return ""
    cmds = []
    for line in GATE_LOG.read_text(encoding="utf-8").splitlines():
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("conv") == conversation_id and rec.get("decision") in ("ask", "deny"):
            c = (rec.get("args") or {}).get("CommandLine")
            if c:
                cmds.append(f"`{c[:200]}` ({rec['decision']}: {rec.get('reason') or 'ngoài allow-list'})")
    return "; ".join(cmds[-3:])


CHAINS = ROOT / ".Agent" / "agy" / "model_chains.json"
QUOTA_ERROR = re.compile(r"quota|rate.?limit|429|resource.?exhausted|usage limit|limit reached", re.I)


def pool_of(model: str) -> str | None:
    if model.startswith("gemini-"):
        return "Gemini Models"
    if model.startswith(("claude-", "gpt-")):
        return "Claude and GPT models"
    return None


def read_usage() -> dict[str, dict[str, int]]:
    """{pool: {"five_hour": pct, "weekly": pct}} from `agy usage`; empty if unreadable."""
    try:
        p = subprocess.run([str(AGY), "usage"], capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
        txt = p.stdout
    except Exception as e:
        return {"_error": {"exception": repr(e)[:300]}}  # type: ignore[dict-item]
    usage: dict[str, dict[str, int]] = {}
    for line in txt.splitlines():
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) >= 3 and parts[2].endswith("%"):
            key = "five_hour" if "Five Hour" in parts[1] else "weekly" if "Weekly" in parts[1] else None
            if key:
                usage.setdefault(parts[0], {})[key] = int(parts[2].rstrip("%"))
    if not usage:  # unknown quota: callers treat missing pools as "not known to be low"
        usage["_error"] = {"exit": p.returncode, "out": (p.stdout + p.stderr)[-400:]}  # type: ignore[dict-item]
    return usage


def candidates(a) -> tuple[list[str], dict]:
    if a.model:
        return [a.model, *(a.fallback.split(",") if a.fallback else [])], {}
    cfg = json.loads(CHAINS.read_text(encoding="utf-8"))
    return list(cfg["roles"][a.role]), cfg.get("thresholds", {})


def pick(models: list[str], thresholds: dict, usage: dict) -> tuple[str | None, list[str]]:
    """First runnable model with quota; plus notes on what was skipped and why."""
    notes = []
    for m in models:
        if m == "STOP" or m.startswith("claude-pro:"):
            notes.append(f"{m}: cần orchestrator xử lý (không chạy qua agy)")
            return m, notes
        pool = usage.get(pool_of(m) or "", {})
        fh, wk = pool.get("five_hour"), pool.get("weekly")
        if fh is not None and fh < thresholds.get("five_hour_min_pct", 15):
            notes.append(f"{m}: bỏ qua, quota 5 giờ còn {fh}%")
            continue
        if wk is not None and wk < thresholds.get("weekly_min_pct", 10):
            notes.append(f"{m}: bỏ qua, quota tuần còn {wk}%")
            continue
        return m, notes
    return None, notes


def prepare_worktree(wt: Path, write_allow: list[str]) -> bool:
    """Make the gate visible to Antigravity (.agents junction) and record the folders the worker may write."""
    link = wt / ".agents"
    if not link.exists():
        made = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(wt / ".Agent")],
                              capture_output=True, text=True)
        if made.returncode != 0:
            print(f"không tạo được junction {link}: {made.stderr.strip()}", file=sys.stderr)
            return False
    if not (wt / ".agents" / "hooks.json").is_file():
        print(f"thiếu {wt / '.Agent' / 'hooks.json'}: worktree chưa có gate, không giao việc", file=sys.stderr)
        return False
    allow_file = wt / ".handoff" / "gate_allow.json"
    allow_file.parent.mkdir(parents=True, exist_ok=True)
    # Overwritten per dispatch: a run only gets the folders its own card needs.
    allow_file.write_text(json.dumps({"write_allow": [str(Path(d).resolve()) for d in write_allow]},
                                     ensure_ascii=False, indent=2), encoding="utf-8")
    return True


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    if sys.argv[1:] == ["--usage"]:  # quota of the Antigravity pools; agy may not be on PATH
        print(json.dumps(read_usage(), ensure_ascii=False, indent=2))
        return 0
    ap.add_argument("worktree")
    ap.add_argument("card", type=Path)
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--role", help="role in .Agent/agy/model_chains.json (audit, research, implement, review, ...)")
    who.add_argument("--model", help="explicit model id (optionally with --fallback a,b)")
    ap.add_argument("--fallback", help="comma-separated fallback models for --model")
    ap.add_argument("--resume", help="conversation_id of an earlier run to continue (same model)")
    ap.add_argument("--timeout", default="0s", help="agy --print-timeout, e.g. 45m")
    ap.add_argument("--dry-run", action="store_true", help="only show which model would run")
    ap.add_argument("--add-dir", action="append", default=[], help="folder outside the repo the worker may read")
    ap.add_argument("--write-allow", action="append", default=[], help="folder outside the repo the worker may write")
    a = ap.parse_args()

    models, thresholds = candidates(a)
    usage = read_usage()
    model, notes = pick(models, thresholds, usage)
    if a.dry_run or model is None or model == "STOP" or model.startswith("claude-pro:"):
        status = ("DRY_RUN" if a.dry_run and model and ":" not in model and model != "STOP"
                  else "ALL_POOLS_EXHAUSTED" if model is None
                  else "STOP_DEFER_TO_OPUS" if model == "STOP" else "USE_CLAUDE_PRO_SUBAGENT")
        print(json.dumps({"status": status, "model": model, "skipped": notes, "usage": usage},
                         ensure_ascii=False, indent=2))
        return 0 if a.dry_run else 3

    wt = MAIN / ".worktrees" / a.worktree
    card = a.card if a.card.is_absolute() else (Path.cwd() / a.card)
    if not wt.is_dir() or not card.is_file():
        print(f"worktree hoặc card không tồn tại: {wt} | {card}", file=sys.stderr)
        return 2
    if not prepare_worktree(wt, a.write_allow):
        return 2

    prompt = (
        f"Bạn là worker trong dự án Trợ lý luật dân sự, làm việc trong worktree hiện tại. "
        f"Đọc AGENTS.md rồi thực hiện task card sau. Không làm ngoài phạm vi card; "
        f"gặp chỗ cần quyết định thì dừng và đưa vào decisions_needed.\n"
        f"{SHELL_RULES}\n\n"
        f"--- TASK CARD ({card.name}) ---\n{card.read_text(encoding='utf-8')}"
    )
    tried: list[str] = []
    remaining = models[models.index(model):]
    while True:
        tried.append(model)
        result, proc = run_agy(prompt, model, a.timeout, wt, a.resume, a.add_dir)
        for _ in range(MAX_RETRIES):
            if not result.get("denied_actions") or not result.get("conversation_id"):
                break
            blocked = blocked_commands(result["conversation_id"])
            retry = (
                "Một lệnh của bạn bị hook từ chối nên lượt trước dừng giữa chừng"
                + (f": {blocked}" if blocked else "")
                + f".\n{SHELL_RULES}\nTiếp tục task card bằng lệnh được phép hoặc công cụ đọc/ghi file; "
                "nếu không thể làm tiếp thì trả status=blocked và ghi lý do vào open_issues."
            )
            result, proc = run_agy(retry, model, a.timeout, wt, result["conversation_id"], a.add_dir)
        quota_hit = (proc.returncode != 0 or result.get("status") != "SUCCESS") and QUOTA_ERROR.search(
            proc.stderr + json.dumps(result, ensure_ascii=False))
        if not quota_hit or a.resume:
            break
        # Quota ran out mid-run: work may be partly done in the worktree; the next model resumes it.
        notes.append(f"{model}: hết quota giữa chừng, chuyển model")
        prompt = ("Một worker trước hết quota giữa chừng; worktree có thể đã có thay đổi dở dang "
                  "(xem `git status`, `git diff`). Tiếp tục từ đó.\n" + prompt)
        model, more = pick(remaining[remaining.index(model) + 1:], thresholds, read_usage())
        notes += more
        if model is None or model == "STOP" or model.startswith("claude-pro:"):
            result["_fallback_exhausted"] = model or "ALL_POOLS_EXHAUSTED"
            break

    INBOX.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_file = INBOX / f"{card.stem}.{stamp}.json"
    result.pop("json_schema", None)
    result.update({"_card": str(card), "_worktree": a.worktree, "_model": tried[-1],
                   "_models_tried": tried, "_fallback_notes": notes,
                   "_exit": proc.returncode, "_stderr_tail": proc.stderr[-2000:]})
    out_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"\n[saved] {out_file}", file=sys.stderr)
    return 0 if proc.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
