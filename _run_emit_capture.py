import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
out = ROOT / "_w58_emit_output.txt"
cmds = [
    ["py", "-3", str(ROOT / "_atlas_w58_emit.py")],
    ["python", str(ROOT / "_atlas_w58_emit.py")],
    ["python3", str(ROOT / "_atlas_w58_emit.py")],
]
for cmd in cmds:
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=120)
        out.write_text(
            f"COMMAND: {' '.join(cmd)}\n"
            f"EXIT: {r.returncode}\n"
            f"--- STDOUT ---\n{r.stdout}\n"
            f"--- STDERR ---\n{r.stderr}\n",
            encoding="utf-8",
        )
        if r.returncode == 0 or r.stdout or r.stderr:
            break
    except FileNotFoundError:
        continue
    except Exception as e:
        out.write_text(f"ERROR: {e}\n", encoding="utf-8")
        sys.exit(1)
