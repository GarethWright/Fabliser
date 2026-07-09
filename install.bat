@echo off
rem Fabliser installer for Windows. Finds a working Python 3 and runs install.py.
setlocal

py -3 -c "raise SystemExit(0)" >nul 2>nul
if not errorlevel 1 (set "PYCMD=py -3" & goto run)

python -c "import sys; raise SystemExit(0 if sys.version_info[0]==3 else 1)" >nul 2>nul
if not errorlevel 1 (set "PYCMD=python" & goto run)

python3 -c "raise SystemExit(0)" >nul 2>nul
if not errorlevel 1 (set "PYCMD=python3" & goto run)

echo error: Python 3 is required for Fabliser (the hooks are Python scripts).
echo Install it from https://www.python.org/downloads/ or the Microsoft Store, then re-run install.bat.
exit /b 1

:run
%PYCMD% "%~dp0install.py" %*
exit /b %errorlevel%
