"""Quản lý worktree và khóa ghi cho các mục `ide/*`. Chỉ dùng thư viện chuẩn.

Luật đứng sau script: `.Agent/rules/jobs.md`. Chạy từ bất kỳ worktree nào của repo:

    python .Agent/scripts/wt.py new 003-ocr                 # mục mới: ide/003-ocr từ origin/main
    python .Agent/scripts/wt.py child 003-ocr T05           # job song song: ide/003-ocr--t05 từ ide/003-ocr
    python .Agent/scripts/wt.py claim 003-ocr --agent sonnet --job T04
    python .Agent/scripts/wt.py release 003-ocr
    python .Agent/scripts/wt.py sync 003-ocr                # R-sync: merge origin/main vào nhánh
    python .Agent/scripts/wt.py merge-child 003-ocr T05     # gộp job con về nhánh mục, gỡ worktree con
    python .Agent/scripts/wt.py list
    python .Agent/scripts/wt.py prune [--yes]               # gỡ worktree có nhánh đã vào main
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

LEASE = ".lease"
LEASE_MAX_HOURS = 2


def git(*args: str, cwd: Path | None = None, check: bool = True) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and out.returncode != 0:
        sys.exit(f"git {' '.join(args)} lỗi:\n{out.stderr.strip()}")
    return out.stdout.strip()


def repo_root() -> Path:
    """Thư mục checkout chính (nơi có .worktrees/), dù đang đứng trong worktree nào."""
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common.parent


def wt_dir(name: str) -> Path:
    return repo_root() / ".worktrees" / name


def branch_of(name: str) -> str:
    return f"ide/{name}"


def child_name(parent: str, job: str) -> str:
    return f"{parent}--{job.lower()}"


def worktrees() -> list[dict]:
    items, cur = [], {}
    for line in git("worktree", "list", "--porcelain").splitlines() + [""]:
        if not line:
            if cur:
                items.append(cur)
            cur = {}
        elif line.startswith("worktree "):
            cur["path"] = Path(line[9:])
        elif line.startswith("branch "):
            cur["branch"] = line[7:].removeprefix("refs/heads/")
    return items


def read_lease(path: Path) -> dict | None:
    f = path / LEASE
    if not f.exists():
        return None
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {"agent": "?", "job": "?", "since": "?"}


def lease_age_hours(lease: dict) -> float | None:
    try:
        since = datetime.fromisoformat(lease["since"])
    except (KeyError, ValueError):
        return None
    return (datetime.now(timezone.utc) - since).total_seconds() / 3600


def need_dir(name: str) -> Path:
    path = wt_dir(name)
    if not path.is_dir():
        sys.exit(f"Không có worktree {path}. Tạo bằng: wt.py new {name}")
    return path


def cmd_new(a) -> None:
    path = wt_dir(a.name)
    if path.exists():
        sys.exit(f"{path} đã tồn tại.")
    git("fetch", "-q", "origin")
    base = a.base or "origin/main"
    git("worktree", "add", str(path), "-b", branch_of(a.name), base)
    print(f"Tạo {path}\n  nhánh {branch_of(a.name)} từ {base}")


def cmd_child(a) -> None:
    parent = need_dir(a.parent)
    name = child_name(a.parent, a.job)
    path = wt_dir(name)
    if path.exists():
        sys.exit(f"{path} đã tồn tại.")
    git("worktree", "add", str(path), "-b", branch_of(name), branch_of(a.parent))
    print(f"Tạo worktree con {path}\n  nhánh {branch_of(name)} từ {branch_of(a.parent)} (worktree mục: {parent})")


def cmd_claim(a) -> None:
    path = need_dir(a.name)
    lease = read_lease(path)
    if lease and not a.force:
        age = lease_age_hours(lease)
        if age is None or age < LEASE_MAX_HOURS:
            sys.exit(f"Đang bị giữ: {lease}. Chờ, tách worktree con (wt.py child), hoặc --force nếu chắc khóa đã chết.")
        print(f"Khóa cũ quá {LEASE_MAX_HOURS} giờ, ghi đè: {lease}")
    data = {"agent": a.agent, "job": a.job, "since": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (path / LEASE).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"{a.name}: {a.agent} giữ, job {a.job}")


def cmd_release(a) -> None:
    f = need_dir(a.name) / LEASE
    if f.exists():
        f.unlink()
        print(f"{a.name}: đã trả khóa")
    else:
        print(f"{a.name}: không có khóa")


def cmd_sync(a) -> None:
    path = need_dir(a.name)
    if git("status", "--porcelain", "--untracked-files=no", cwd=path):
        sys.exit(f"{path} có thay đổi chưa commit; commit trước rồi sync.")
    git("fetch", "-q", "origin")
    behind = git("rev-list", "--count", "HEAD..origin/main", cwd=path)
    if behind == "0":
        print(f"{a.name}: đã cập nhật với origin/main")
        return
    out = subprocess.run(["git", "merge", "--no-edit", "origin/main"], cwd=path, capture_output=True, text=True,
                         encoding="utf-8")
    if out.returncode != 0:
        sys.exit(f"{a.name}: merge origin/main có xung đột. Giải quyết trong {path} rồi commit.\n{out.stdout}")
    print(f"{a.name}: đã merge {behind} commit từ origin/main")


def cmd_merge_child(a) -> None:
    parent = need_dir(a.parent)
    name = child_name(a.parent, a.job)
    child = need_dir(name)
    if git("status", "--porcelain", "--untracked-files=no", cwd=child):
        sys.exit(f"{child} có thay đổi chưa commit.")
    if read_lease(child):
        sys.exit(f"{child} còn khóa: {read_lease(child)}. Trả khóa trước (wt.py release {name}).")
    out = subprocess.run(["git", "merge", "--no-ff", "--no-edit", branch_of(name)], cwd=parent, capture_output=True,
                         text=True, encoding="utf-8")
    if out.returncode != 0:
        sys.exit(f"Merge {branch_of(name)} vào {branch_of(a.parent)} có xung đột; giải quyết trong {parent}.\n{out.stdout}")
    if subprocess.run(["git", "merge-base", "--is-ancestor", branch_of(name), branch_of(a.parent)]).returncode != 0:
        sys.exit(f"{branch_of(name)} chưa nằm trong {branch_of(a.parent)} sau merge; dừng, không xóa gì.")
    git("worktree", "remove", str(child))
    git("branch", "-D", branch_of(name))
    print(f"Đã gộp {branch_of(name)} vào {branch_of(a.parent)}, gỡ {child}")


def merged_into_main(branch: str) -> bool:
    """Nhánh đã vào main: PR của nó đã merge, hoặc nhánh remote đã bị xóa (sau merge) và không còn commit nào ngoài main.

    Không dùng riêng "0 commit ngoài main": worktree vừa tạo cũng thỏa điều đó.
    """
    track = git("for-each-ref", "--format=%(upstream:track)", f"refs/heads/{branch}", check=False)
    if track == "[gone]" and git("rev-list", "--count", f"origin/main..{branch}", check=False) == "0":
        return True
    out = subprocess.run(["gh", "pr", "list", "--state", "merged", "--head", branch, "--json", "number"],
                         capture_output=True, text=True, encoding="utf-8")
    return out.returncode == 0 and out.stdout.strip() not in ("", "[]")


def cmd_prune(a) -> None:
    git("fetch", "-q", "--prune", "origin")
    root = repo_root() / ".worktrees"
    found = False
    for w in worktrees():
        path, branch = w["path"], w.get("branch")
        if root not in path.parents or not branch:
            continue
        if not merged_into_main(branch):
            continue
        found = True
        if git("status", "--porcelain", cwd=path):
            print(f"BỎ QUA {path}: còn thay đổi chưa commit")
            continue
        if read_lease(path):
            print(f"BỎ QUA {path}: còn khóa {read_lease(path)}")
            continue
        if not a.yes:
            print(f"SẼ GỠ {path} ({branch})")
            continue
        git("worktree", "remove", str(path))
        git("branch", "-D", branch)
        print(f"Đã gỡ {path} và nhánh {branch}")
    if not found:
        print("Không có worktree nào đã vào main.")
    elif not a.yes:
        print("Chạy lại với --yes để gỡ.")


def cmd_list(_a) -> None:
    root = repo_root() / ".worktrees"
    for w in worktrees():
        path, branch = w["path"], w.get("branch", "(detached)")
        if root not in path.parents:
            continue
        behind = git("rev-list", "--count", f"{branch}..origin/main", check=False) or "?"
        ahead = git("rev-list", "--count", f"origin/main..{branch}", check=False) or "?"
        lease = read_lease(path)
        held = f"giữ: {lease['agent']} ({lease['job']})" if lease else "trống"
        print(f"{path.name:32} {branch:36} +{ahead}/-{behind} so với main   {held}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new"); s.add_argument("name"); s.add_argument("--base"); s.set_defaults(f=cmd_new)
    s = sub.add_parser("child"); s.add_argument("parent"); s.add_argument("job"); s.set_defaults(f=cmd_child)
    s = sub.add_parser("claim"); s.add_argument("name"); s.add_argument("--agent", required=True)
    s.add_argument("--job", required=True); s.add_argument("--force", action="store_true"); s.set_defaults(f=cmd_claim)
    s = sub.add_parser("release"); s.add_argument("name"); s.set_defaults(f=cmd_release)
    s = sub.add_parser("sync"); s.add_argument("name"); s.set_defaults(f=cmd_sync)
    s = sub.add_parser("merge-child"); s.add_argument("parent"); s.add_argument("job"); s.set_defaults(f=cmd_merge_child)
    s = sub.add_parser("list"); s.set_defaults(f=cmd_list)
    s = sub.add_parser("prune"); s.add_argument("--yes", action="store_true"); s.set_defaults(f=cmd_prune)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
