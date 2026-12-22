#!/bin/bash
# The maintained source is the combined mb.lua, not the old modular snapshot.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
python3 - <<'MB_CHECK'
from pathlib import Path
import subprocess, tempfile
s=Path("mb.lua").read_text()
assert s.strip().startswith("<") and s.strip().endswith(">")
assert "local mb = {}" in s, "MB namespace missing"
assert "function mb_toggle_control()" in s and "function mb_show_status()" in s
rc=Path("mb.rc").read_text()
assert "===mb_toggle_control" in rc and "===mb_show_status" in rc
assert "include = mb.lua" in rc
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"mb.chunk.lua"
    p.write_text(s.strip()[1:-1])
    subprocess.run(["luajit","-b",str(p),str(Path(td)/"mb.luac")],check=True)
print("MB Lua + macro validation OK")
MB_CHECK
