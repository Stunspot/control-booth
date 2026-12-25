"""Native file-entry icons for an existing exported explorer."""
from __future__ import annotations
import base64
import os
from pathlib import Path
import plistlib
import subprocess
import sys

MAC_SCRIPT = "archive-loom-native-icons.js"
MAC_ENTRY = "Open Archive Loom.command"
MAC_LOCATION = "Archive Loom.webloc"
WINDOWS_ENTRY = "Open Archive Loom.lnk"

def _powershell_string(value):
    return "'" + str(value).replace("'", "''") + "'"

def _create_native_entrypoints(directory):
    directory = Path(directory).resolve()
    index = directory / "index.html"
    ico = directory / "archive-loom.ico"
    icns = directory / "archive-loom.icns"
    if not all(p.is_file() for p in (index, ico, icns, directory / MAC_SCRIPT)):
        raise OSError("Explorer icon/entry files are incomplete")
    location = directory / MAC_LOCATION
    with location.open("xb") as handle:
        plistlib.dump({"URL": index.as_uri()}, handle, fmt=plistlib.FMT_XML)
    command = directory / MAC_ENTRY
    shell = (
        "#!/bin/sh\nset -eu\n"
        'here=$(CDPATH= cd "$(dirname "$0")" && pwd)\n'
        'if ! /usr/bin/osascript -l JavaScript "$here/' + MAC_SCRIPT + '" '
        '"$here/archive-loom.icns" "$here/' + MAC_ENTRY + '" '
        '"$here/' + MAC_LOCATION + '"; then\n'
        "  printf 'Archive Loom native icon could not be applied; opening the explorer.\\n' >&2\n"
        "fi\n"
        '/usr/bin/open "$here/index.html"\n'
    )
    with command.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(shell)
    command.chmod(0o755)
    if os.name == "nt":
        link = directory / WINDOWS_ENTRY
        script = (
            "$ErrorActionPreference='Stop';"
            "$shell=New-Object -ComObject WScript.Shell;"
            f"$link=$shell.CreateShortcut({_powershell_string(link)});"
            f"$link.TargetPath={_powershell_string(index)};"
            f"$link.WorkingDirectory={_powershell_string(directory)};"
            f"$link.IconLocation={_powershell_string(str(ico)+',0')};"
            "$link.Description='Archive Loom explorer';$link.Save()"
        )
        encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
        powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        result = subprocess.run(
            [str(powershell), "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode or not link.is_file():
            raise OSError("Windows explorer icon shortcut was not created: " + result.stderr[:240])
    elif sys.platform == "darwin":
        result = subprocess.run(
            ["/usr/bin/osascript", "-l", "JavaScript", str(directory / MAC_SCRIPT),
             str(icns), str(command), str(location)],
            capture_output=True, text=True, timeout=15,
        )
        if result.returncode:
            raise OSError("macOS explorer entry icons were not applied: " + result.stderr[:240])

def create_native_entrypoints(directory):
    """Keep the browser export usable when a native icon facility is unavailable."""
    try:
        _create_native_entrypoints(directory)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {
            "status": "unavailable",
            "platform": sys.platform,
            "message": "Native entry icon application is unavailable; open index.html directly.",
            "detail": str(error)[:240],
        }
    return {
        "status": "bound" if os.name == "nt" or sys.platform == "darwin" else "platform_assets",
        "platform": sys.platform,
    }
