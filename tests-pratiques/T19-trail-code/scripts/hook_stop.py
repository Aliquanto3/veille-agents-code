"""Hook Stop du banc T19 : lance le contrôle rapide d'agent-cost-kit et journalise chaque déclenchement."""

import datetime
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent


def main() -> int:
    try:
        entree = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        entree = {}
    r = subprocess.run(
        [sys.executable, str(ICI / "controle_rapide.py"), "--max-blocages", "2"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    ligne = {
        "t": datetime.datetime.now().isoformat(timespec="seconds"),
        "code": r.returncode,
        "stop_hook_active": entree.get("stop_hook_active"),
        "stderr": r.stderr[-400:],
    }
    with (ICI / "journal.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    sys.stderr.write(r.stderr)
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
