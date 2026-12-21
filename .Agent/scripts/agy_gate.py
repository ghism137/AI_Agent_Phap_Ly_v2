"""Gate for Antigravity (agy / Gemini / Claude-in-Antigravity) workers: PreToolUse hook (.Agent/hooks.json).

Adapted from the vi-tinh project's .agents/agy_gate.py, self-contained (this repo has no Claude spec gate).
Rules (AGENTS.md, .Agent/rules/*):
  - never write the agent config, spec-kit, CI, git internals or STATE.md; never read or write .env files;
  - outside the repo, write only under the folders of <worktree>/.handoff/gate_allow.json (set per dispatch by
    .Agent/scripts/dispatch.py --write-allow), and never delete, move or rename there;
  - no push, branch/worktree removal, reset --hard, clean -f, --no-verify;
  - read-only web tools (search_web, read_url_content) and shell commands on the allow-list are auto-approved;
    anything else gets "ask" (= denied in headless agy -p runs).

Antigravity hooks fail OPEN on errors, so this script always exits 0 with a JSON decision; an internal error
becomes "deny" (fail closed).
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

GATE_REL = Path(".Agent") / "scripts" / "agy_gate.py"

PROTECTED = re.compile(
    r"^(?:\.Agent|\.agents|\.claude|\.specify|\.github|\.git)(?:/|$)|^STATE\.md$|^\.handoff/(?:gate\.log|gate_allow\.json)$",
    re.I,
)
ENV_FILE = re.compile(r"(?:^|[\\/])\.env(?:\.[\w-]+)?$|(?:^|[\\/])[\w-]+\.env$", re.I)
ENV_IN_SHELL = re.compile(r"(?:^|[\s\\/'\"])\.env\b(?!\.example)", re.I)
PROTECTED_SHELL = re.compile(r"\.Agent[\\/]|\.agents[\\/]|\.claude[\\/]|\.specify[\\/]|\.github[\\/]|hooks\.json|"
                             r"core\.hooksPath|gate_allow\.json|STATE\.md", re.I)
SHELL_WRITE = re.compile(r">|\b(?:rm|del|erase|rd|rmdir|mv|move|cp|copy|ren|rename|sed\s+-i|tee|mklink|"
                         r"Remove-Item|Move-Item|Copy-Item|Rename-Item|Set-Content|Add-Content|Out-File|"
                         r"New-Item|Clear-Content|git\s+(?:checkout|restore|rm|mv|apply|config))\b", re.I)
FORBIDDEN_GIT = re.compile(
    r"\bgit\s+(push|branch\s+-[dD]\b|worktree\s+remove|reset\s+--hard|clean\s+-[a-z]*f)"
    r"|--no-verify\b|\bgit\b[^|;&]*\s-n\b(?=[^|;&]*\bcommit\b)",
    re.I,
)

PY = r"(?:\S*python(?:3(?:\.\d+)?)?(?:\.exe)?|py|uv\s+run(?:\s+python)?)"
SAFE_SEGMENT = re.compile(
    r"^(?:"
    r"cd\s+\S+"
    r"|" + PY + r"\s+-m\s+unittest\b[^<>]*"
    r"|git\s+(?:status|diff|log|show|add|commit|rev-parse|branch\s+--show-current|ls-files)\b[^<>]*"
    r"|(?:Get-ChildItem|Get-Content|Select-String|Test-Path|Get-Location|Write-Output|echo|dir|ls|pwd)\b[^<>{}]*"
    r")$",
    re.I,
)
SEGMENT_SPLIT = re.compile(r"\s*(?:&&|\|\||;|\|)\s*")

CONTROL_TOOL = re.compile(r"^(?:finish|task_boundary|notify_user|think|todo\w*)$", re.I)
# Read-only web tools: needed to check legal status on official sites; "ask" would deny them in headless runs.
WEB_TOOL = re.compile(r"^(?:search_web|read_url_content|read_url|web_search|web_fetch|fetch_url)$", re.I)
DESTRUCTIVE_TOOL = re.compile(r"delete|remove|move|rename", re.I)
WRITE_TOOL = re.compile(r"write|edit|replace|create|delete|remove|move|rename|patch|notebook", re.I)
SHELL_TOOL = re.compile(r"run_command|shell|terminal|bash|powershell", re.I)
# Argument names that hold paths ("Target" of edit_file is old TEXT, so a bare "target" must never match).
PATH_KEY = re.compile(r"(?:^|_)?(?:path|file|filepath|targetfile|absolutepath|dir|directory|uri|"
                      r"source|sourcepath|destination|destinationpath|dest)s?$", re.I)

_CTX: dict = {}
_LOG: Path | None = None


def log(decision: str, reason: str) -> None:
    """Best-effort audit trail (gitignored .handoff/gate.log of the worktree). Never blocks the hook."""
    try:
        if _LOG is None:
            return
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        rec = {"t": dt.datetime.now().isoformat(timespec="seconds"), "decision": decision,
               "reason": reason[:200], **_CTX}
        with _LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def out(decision: str, reason: str = "") -> None:
    log(decision, reason)
    payload = {"decision": decision}
    if reason:
        payload["reason"] = f"[gate/agy] {reason}"
    sys.stdout.buffer.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    sys.stdout.flush()


def find_repo_root(start: Path) -> Path | None:
    """Nearest ancestor that is a git checkout (main or worktree) carrying this gate."""
    p = start if start.is_dir() else start.parent
    for d in (p, *p.parents):
        if (d / GATE_REL).is_file() and (d / ".git").exists():
            return d
    return None


def write_allow(root: Path | None) -> list[Path]:
    if root is None:
        return []
    f = root / ".handoff" / "gate_allow.json"
    if not f.is_file():
        return []
    return [Path(x).resolve() for x in json.loads(f.read_text(encoding="utf-8")).get("write_allow", [])]


def path_args(args: dict) -> list[str]:
    vals: list[str] = []
    for k, v in args.items():
        if not PATH_KEY.search(k):
            continue
        if isinstance(v, str) and v:
            vals.append(v)
        elif isinstance(v, list):
            vals.extend(x for x in v if isinstance(x, str) and x)
    vals = [v[len("file:///"):] if v.lower().startswith("file:///") else v for v in vals]
    return [v for v in vals if "\n" not in v and len(v) < 1024]  # a path is one short line


def check_path(raw: str, cwd: Path, tool: str) -> tuple[str | None, bool]:
    """(deny reason or None, explicitly allowed outside the repo)."""
    p = Path(raw)
    if not p.is_absolute():
        p = cwd / p
    p = p.resolve()
    if ENV_FILE.search(p.as_posix()):
        return "Không đọc, ghi hay xóa file .env (secret).", False
    if not WRITE_TOOL.search(tool):
        return None, False
    root = find_repo_root(p)
    if root is not None:
        rel = p.relative_to(root.resolve()).as_posix()
        if PROTECTED.search(rel):
            return f"Agent không được sửa '{rel}' (cấu hình agent, spec-kit, CI, git, STATE.md). Chỉ người dùng làm.", False
        return None, False
    if DESTRUCTIVE_TOOL.search(tool):
        return "Ngoài repo: không xóa, di chuyển hay đổi tên file.", False
    for allowed in write_allow(find_repo_root(cwd)):
        if p == allowed or allowed in p.parents:
            return None, True
    return f"Ngoài repo chỉ được ghi vào thư mục card cho phép; '{p}' không nằm trong đó.", False


def check_command(cmd: str) -> str | None:
    if FORBIDDEN_GIT.search(cmd):
        return "Không push, xóa branch/worktree, reset --hard, clean -f hay bỏ qua git hook (AGENTS.md)."
    if ENV_IN_SHELL.search(cmd):
        return "Không đọc hay ghi file .env (secret)."
    if PROTECTED_SHELL.search(cmd) and SHELL_WRITE.search(cmd):
        return "Lệnh shell có thể ghi vào cấu hình agent/cổng (.Agent, .agents, .claude, .specify, .github, hooks.json, STATE.md)."
    return None


def is_safe_command(cmd: str) -> bool:
    if not cmd.strip() or re.search(r"[<>`]|\$\(", cmd):
        return False
    return all(SAFE_SEGMENT.match(seg) for seg in SEGMENT_SPLIT.split(cmd.strip()) if seg)


def decide(data: dict) -> tuple[str, str]:
    global _LOG
    tc = data.get("toolCall") or {}
    name = str(tc.get("name") or "")
    args = tc.get("args") or {}
    cwd = Path(args.get("Cwd") or data.get("cwd") or (data.get("workspacePaths") or ["."])[0])
    root = find_repo_root(cwd)
    _LOG = (root / ".handoff" / "gate.log") if root else None
    _CTX.update({"tool": name, "cwd": str(cwd), "conv": data.get("conversationId"),
                 "args": {k: (v[:300] if isinstance(v, str) else v) for k, v in args.items()
                          if k in ("CommandLine", "Path", "AbsolutePath", "TargetFile", "Cwd")}})
    if CONTROL_TOOL.match(name):
        return "allow", ""  # turn-control tools; "ask" would make headless runs fail to finish
    if WEB_TOOL.match(name):
        return "allow", ""
    if SHELL_TOOL.search(name):
        cmd = str(args.get("CommandLine") or args.get("command") or "")
        reason = check_command(cmd)
        if reason:
            return "deny", reason
        return ("allow", "") if is_safe_command(cmd) else ("ask", "")
    explicit = False
    for raw in path_args(args):
        reason, ok = check_path(raw, cwd, name)
        if reason:
            return "deny", reason
        explicit = explicit or ok
    # Explicitly allowed outside writes are our own policy; everything else defers to Antigravity's rules.
    return ("allow", "") if explicit else ("ask", "")


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
        decision, reason = decide(data)
        out(decision, reason)
    except Exception as e:  # fail closed: Antigravity would otherwise let the call through
        out("deny", f"Lỗi nội bộ của hook, chặn để an toàn: {e!r}")


if __name__ == "__main__":
    main()
