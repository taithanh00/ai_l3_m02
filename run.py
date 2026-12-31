"""Chạy các phiên agent song song, mỗi phiên một git worktree, rồi gộp qua một đầu mối.

Chạy: python run.py            (kết quả ghi vào evidence/, repo thật ở workspace/)
"""
import sys
from pathlib import Path

from multi.contract import load_contract
from multi.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent
MAX_SESSIONS = 4


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    contracts = [load_contract(path) for path in sorted((ROOT / "contracts").glob("*.json"))]
    if not 2 <= len(contracts) <= MAX_SESSIONS:
        raise SystemExit(f"Cần 2 đến {MAX_SESSIONS} bản giao việc")
    pipeline = Pipeline(ROOT)
    passed = False
    if pipeline.delegate(contracts):
        passed, _ = pipeline.merge(contracts)
    else:
        pipeline.report.append("DỪNG: không gộp.")
    pipeline.save()
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
