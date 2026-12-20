"""Gom trạng thái kỹ thuật (mục, worktree, job, agent, PR, CI, issue) thành một khối Markdown cho STATE.md.

    python .Agent/scripts/status.py            # in ra màn hình
    python .Agent/scripts/status.py --write    # thay khối giữa <!-- status:begin --> và <!-- status:end --> trong STATE.md
    python .Agent/scripts/status.py --offline  # không gọi GitHub, không fetch

Nguồn: nhánh `ide/*` (local và origin), `.worktrees/*/.lease`, `specs/*/tasks.md` trên từng nhánh, dòng `Job:`/`Agent:`
trong commit, `gh` (PR, CI, issue). Định dạng dòng job: `.Agent/rules/jobs.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wt import LEASE_MAX_HOURS, lease_age_hours, read_lease, repo_root, worktrees  # noqa: E402

BEGIN, END = "<!-- status:begin -->", "<!-- status:end -->"
TASK = re.compile(r"^\s*- \[( |x|X)\] (T\d+)\b(.*)$")
ROLE = re.compile(r"\[([a-z]+)@([^\]\s]+)\]")
STATE = re.compile(r"\[(giao|chạy|review|kẹt)\]")
STALE_DAYS, BEHIND_MAX = 7, 30


def run(*args: str, cwd: Path | None = None) -> tuple[int, str]:
    out = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return out.returncode, out.stdout.strip()


def git(*args: str) -> str:
    return run("git", *args)[1]


def gh_json(*args: str):
    code, out = run("gh", *args)
    if code != 0 or not out:
        return None
    try:
        return json.loads(out)
    except ValueError:
        return None


def repo_slug() -> str:
    url = git("remote", "get-url", "origin")
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    return m.group(1) if m else ""


def rollup(checks: list[dict]) -> str:
    if not checks:
        return "—"
    states = {(c.get("conclusion") or c.get("state") or c.get("status") or "").upper() for c in checks}
    if states & {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED"}:
        return "đỏ"
    if states & {"PENDING", "IN_PROGRESS", "QUEUED", "EXPECTED", "WAITING", ""}:
        return "đang chạy"
    return "xanh"


def branches() -> dict[str, str]:
    """ide/* → ref đọc được (ưu tiên nhánh local vì mới hơn)."""
    refs = {}
    for line in git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/ide/").splitlines():
        refs[line.removeprefix("origin/")] = line
    for line in git("for-each-ref", "--format=%(refname:short)", "refs/heads/ide/").splitlines():
        refs[line] = line
    return refs


def tasks_on(ref: str) -> list[tuple[str, list[dict]]]:
    """Các tasks.md mà nhánh này sửa so với main: [(path, [job...])]."""
    paths = git("diff", "--name-only", f"origin/main...{ref}", "--", "specs").splitlines()
    result = []
    for path in sorted(p for p in paths if p.endswith("/tasks.md")):
        code, text = run("git", "show", f"{ref}:{path}")
        if code != 0:
            continue
        jobs = []
        for line in text.splitlines():
            m = TASK.match(line)
            if not m:
                continue
            role = ROLE.search(m.group(3))
            state = STATE.search(m.group(3))
            jobs.append({"id": m.group(2), "done": m.group(1) != " ",
                         "role": role.group(1) if role else "", "agent": role.group(2) if role else "",
                         "state": state.group(1) if state else ""})
        result.append((path, jobs))
    return result


def commit_jobs(ref: str, base: str = "origin/main") -> tuple[Counter, int]:
    """Số commit nhắc tới từng job, và số commit (không tính merge) thiếu dòng Job:."""
    out = git("log", "--no-merges", f"{base}..{ref}",
              "--format=%H<<J>>%(trailers:key=Job,valueonly,separator=%x2C)<<E>>")
    counts, missing = Counter(), 0
    for rec in out.split("<<E>>"):
        if "<<J>>" not in rec:
            continue
        jobs = [j for j in re.split(r"[,\s]+", rec.split("<<J>>", 1)[1]) if j]
        if not jobs:
            missing += 1
        for job in jobs:
            counts[job.upper()] += 1
    return counts, missing


def build(offline: bool) -> str:
    if not offline:
        run("git", "fetch", "-q", "--prune", "origin")
    slug = repo_slug()
    now = datetime.now().astimezone()
    wt_root = repo_root() / ".worktrees"
    local = {w.get("branch"): w["path"] for w in worktrees() if wt_root in w["path"].parents}

    prs = {} if offline else {p["headRefName"]: p for p in gh_json(
        "pr", "list", "--state", "open", "--json", "number,url,headRefName,isDraft,statusCheckRollup") or []}

    rows, agents, warns = [], [], []
    all_branches = branches()
    for branch, ref in sorted(all_branches.items()):
        if "--" in branch:
            continue  # nhánh con: hiện dưới nhánh mục

        ahead = git("rev-list", "--count", f"origin/main..{ref}")
        behind = git("rev-list", "--count", f"{ref}..origin/main")
        if ahead == "0" and branch not in local:
            continue  # nhánh đã vào main, chỉ còn trên remote
        last = git("log", "-1", "--format=%cI", ref)
        age = (now - datetime.fromisoformat(last)).days if last else 0
        path = local.get(branch)
        lease = read_lease(path) if path else None
        pr = prs.get(branch)
        task_files = tasks_on(ref)
        counts, missing = commit_jobs(ref)

        done = total = 0
        links = []
        for tpath, jobs in task_files:
            total += len(jobs)
            done += sum(j["done"] for j in jobs)
            links.append(f"[{tpath.split('/')[1]}](https://github.com/{slug}/blob/{branch}/{tpath})")
            for j in jobs:
                if j["done"]:
                    continue
                if j["state"]:
                    agents.append((j["agent"] or "?", j["role"] or "?", j["id"], j["state"], branch))
                if j["state"] == "kẹt":
                    warns.append(f"`{branch}` {j['id']} kẹt ({j['agent'] or 'chưa giao'})")
                elif counts.get(j["id"]) and not j["state"]:
                    warns.append(f"`{branch}` {j['id']} có {counts[j['id']]} commit nhưng tasks.md chưa ghi trạng thái")

        held = "—"
        if lease:
            held = f"{lease.get('agent')} ({lease.get('job')})"
            hours = lease_age_hours(lease)
            if hours is not None and hours >= LEASE_MAX_HOURS:
                warns.append(f"`{branch}` khóa của {lease.get('agent')} đã {hours:.0f} giờ: còn làm hay quên trả?")
        if int(behind or 0) > BEHIND_MAX or age > STALE_DAYS:
            warns.append(f"`{branch}` lệch main {behind} commit, commit cuối {age} ngày trước: chạy `wt.py sync`")
        if missing:
            warns.append(f"`{branch}` có {missing} commit thiếu dòng `Job:`")
        ci = "—"
        pr_cell = "—"
        if pr:
            ci = rollup(pr.get("statusCheckRollup") or [])
            pr_cell = f"[#{pr['number']}]({pr['url']})" + (" nháp" if pr.get("isDraft") else "")
            if ci == "đỏ":
                warns.append(f"`{branch}` PR #{pr['number']} CI đỏ")
        cells = [path.name if path else "(chỉ trên remote)"]
        for child, cref in sorted(all_branches.items()):
            if not child.startswith(branch + "--"):
                continue
            job = child.split("--", 1)[1].upper()
            cpath = local.get(child)
            clease = read_lease(cpath) if cpath else None
            cnew = git("rev-list", "--count", f"{ref}..{cref}")
            cells.append(f"con {job}: +{cnew}" + (f", {clease.get('agent')} giữ" if clease else ""))
            cmiss = commit_jobs(cref, base=ref)[1]
            if cmiss:
                warns.append(f"`{child}` có {cmiss} commit thiếu dòng `Job:`")
        rows.append(f"| `{branch}` | {'<br>'.join(cells)} | {held} | "
                    f"{done}/{total} | +{ahead} / −{behind} | {pr_cell} | {ci} | {', '.join(links) or '—'} |")

    health = []
    if offline:
        health.append("offline: không có số liệu GitHub")
    else:
        run_main = gh_json("run", "list", "--branch", "main", "--workflow", "ci.yml", "--limit", "1",
                           "--json", "conclusion,status")
        if run_main:
            r = run_main[0]
            health.append("CI main " + ({"success": "xanh", "failure": "đỏ"}.get(r.get("conclusion") or "", "đang chạy")))
        else:
            health.append("CI main chưa có")
        issues = gh_json("issue", "list", "--state", "open", "--limit", "500", "--json", "number,labels") or []
        labels = Counter(l["name"] for i in issues for l in i["labels"])
        health += [f"{len(issues)} issue mở", f"P0 mở {labels['P0']}", f"chờ quyết {labels['decision']}",
                   f"quá hạn {labels['stale']}", f"{len(prs)} PR mở"]
    health.append(f"{len(local)} worktree trên máy này")

    lines = [BEGIN, f"## Số liệu kỹ thuật (tự sinh {now:%Y-%m-%d %H:%M}, `python .Agent/scripts/status.py --write`)", "",
             "**Sức khỏe:** " + " · ".join(health), ""]
    lines += ["### Mục đang mở", ""]
    if rows:
        lines += ["| Nhánh | Worktree | Đang giữ | Job xong | So với main | PR | CI | tasks.md |",
                  "|---|---|---|---|---|---|---|---|", *rows]
    else:
        lines.append("Không có nhánh `ide/*` nào đang mở.")
    lines += ["", "### Agent đang giữ việc", ""]
    if agents:
        lines += ["| Agent | Loại | Job | Trạng thái | Nhánh |", "|---|---|---|---|---|"]
        lines += [f"| {a} | {r} | {j} | {s} | `{b}` |" for a, r, j, s, b in sorted(agents)]
    else:
        lines.append("Không có job nào đang giao/chạy/review/kẹt.")
    lines += ["", "### Cảnh báo", ""]
    lines += [f"- {w}" for w in warns] or ["Không có."]
    lines.append(END)
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--write", action="store_true")
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    block = build(a.offline)
    if not a.write:
        print(block)
        return
    state = Path(git("rev-parse", "--show-toplevel")) / "STATE.md"
    text = state.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        sys.exit(f"STATE.md thiếu cặp {BEGIN} … {END}")
    head, rest = text.split(BEGIN, 1)
    tail = rest.split(END, 1)[1]
    state.write_text(head + block + tail, encoding="utf-8", newline="\n")
    print(f"Đã cập nhật {state}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
