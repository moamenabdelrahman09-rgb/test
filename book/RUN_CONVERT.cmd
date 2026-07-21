@echo off
py -3 "d:\work\projects\Project-Atlas\scripts\_convert_brk_lun_din.py" > "d:\work\projects\Project-Atlas\book\_convert_out.txt" 2>&1
echo exit=%ERRORLEVEL%>> "d:\work\projects\Project-Atlas\book\_convert_out.txt"
pause
