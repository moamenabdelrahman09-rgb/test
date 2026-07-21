@echo off
cd /d "d:\work\projects\Project-Atlas"
py -3 _atlas_w58_emit.py > _w58_emit_output.txt 2>&1
if errorlevel 1 (
  python _atlas_w58_emit.py >> _w58_emit_output.txt 2>&1
)
if errorlevel 1 (
  python3 _atlas_w58_emit.py >> _w58_emit_output.txt 2>&1
)
echo EXIT:%ERRORLEVEL%>> _w58_emit_output.txt
