@echo off
setlocal
cd /d "%~dp0"
set "iterations="
set /p "iterations=Iterations (default 1000000, max 100000000): "
if not defined iterations set "iterations=1000000"
rem Reject non-decimal input before passing it to the shell.
setlocal EnableDelayedExpansion
for /f "delims=0123456789" %%A in ("!iterations!") do goto invalid
where py >nul 2>nul
if errorlevel 1 goto python
py -3 tools\benchmark.py --iterations "!iterations!" --repeat 3 --csv benchmark-results.csv
goto done
:python
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3 is required. Install it separately.
  pause
  exit /b 1
)
python tools\benchmark.py --iterations "!iterations!" --repeat 3 --csv benchmark-results.csv
:done
set "rc=!errorlevel!"
echo.
if "!rc!"=="0" echo Results saved to benchmark-results.csv
if not "!rc!"=="0" echo Benchmark reported an error. Read the output above.
pause
exit /b !rc!
:invalid
echo Enter digits only.
pause
exit /b 2
