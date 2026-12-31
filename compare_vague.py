"""Đối chứng: giao việc mơ hồ, không có hợp đồng, trong worktree riêng. Chỉ quan sát, không gộp kết quả.

Chạy: python compare_vague.py
"""
import json
import sys
from pathlib import Path

from multi import contract as contract_module
from multi.pipeline import Pipeline
from multi.repo import add_worktree, changed_files, git, run_tests
from multi.session import run_session

ROOT = Path(__file__).resolve().parent
PROMPT = "Em xem qua phần API giúp anh nhé."


class Vague(contract_module.Contract):
    def prompt(self) -> str:
        return PROMPT


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    pipeline = Pipeline(ROOT)
    tree = add_worktree(pipeline.repo, "vague", pipeline.base)
    limits = {"max_seconds": 170, "max_usd": 0.3}
    session = run_session(Vague("vague", "", ("**",), (), (), ("read", "edit", "pytest"), "", limits), tree)
    text = "\n".join([
        f"# Giao việc mơ hồ: \"{PROMPT}\"", "",
        f"- Trạng thái: {session.status}, {session.seconds}s, {session.tokens} token",
        f"- File đã sửa: {changed_files(tree) or 'không có'}",
        f"- pytest: {run_tests(tree)[1].splitlines()[-1]}", "",
        "## Báo cáo của phiên", "", "```json", json.dumps(session.report, ensure_ascii=False, indent=2), "```", "",
        "## Diff", "", "````diff", git(tree, "diff", "HEAD"), "````", ""])
    (ROOT / "evidence" / "vague.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
