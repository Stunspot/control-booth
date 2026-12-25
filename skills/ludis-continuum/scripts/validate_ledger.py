from __future__ import annotations

# Resolve adjacent native tools after long Windows customer extraction paths.
import os as _entry_os, sys as _entry_sys
_entry_dir = _entry_os.path.dirname(_entry_os.path.abspath(__file__))
if _entry_sys.platform == "win32" and not _entry_dir.startswith("\\\\?\\"):
    _entry_dir = ("\\\\?\\UNC\\" + _entry_dir[2:]) if _entry_dir.startswith("\\\\") else ("\\\\?\\" + _entry_dir)
_entry_sys.path.insert(0, _entry_dir)
import argparse
from pathlib import Path
from ledgerlib import load,validate
def main()->int:
    p=argparse.ArgumentParser();p.add_argument("ledger",type=Path);a=p.parse_args()
    try: errors=validate(load(a.ledger))
    except (OSError,ValueError) as e: print(f"FAIL: {e}");return 2
    for e in errors: print(f"ERROR: {e}")
    print("PASS: campaign ledger valid" if not errors else f"FAIL: {len(errors)} error(s)");return 1 if errors else 0
if __name__=="__main__": raise SystemExit(main())
