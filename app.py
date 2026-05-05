from __future__ import annotations

import argparse
from pathlib import Path

from src.sync import build_report, sync_feeds, write_report

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
DB = ROOT / "hub.db"


def main():
    parser = argparse.ArgumentParser(description="Sync fake store feeds and report inventory/pricing exceptions.")
    parser.add_argument("command", choices=["sync", "report", "export"], nargs="?", default="sync")
    args = parser.parse_args()

    if args.command == "sync":
        sync_log = sync_feeds(DATA, DB)
        report = build_report(DB)
        print(write_report(OUT, report, sync_log))
        return

    if args.command in {"report", "export"}:
        if not DB.exists():
            sync_feeds(DATA, DB)
        report = build_report(DB)
        print(write_report(OUT, report, {"synced_rows": "existing-db", "errors": []}))


if __name__ == "__main__":
    main()
