#!/bin/sh
LUDIS_SCRIPT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)/companion_entry.py"
exec python3 -B -X utf8 "$LUDIS_SCRIPT" launch "$@"
