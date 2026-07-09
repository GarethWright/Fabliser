@echo off
rem Fabliser uninstaller for Windows. Finds a working Python 3 and runs uninstall.py.
setlocal

py -3 -c "raise SystemExit(0)" >nul 2>nul
if not errorlevel 1 (set "PYCMD=py -3" & goto run)

python -c "import sys; raise SystemExit(0 if sys.version_info[0]==3 else 1)" >nul 2>nul
if not errorlevel 1 (set "PYCMD=python" & goto run)

python3 -c "raise SystemExit(0)" >nul 2>nul
if not errorlevel 1 (set "PYCMD=python3" & goto run)

echo error: Python 3 is required. Install it from https://www.python.org/downloads/ or the Microsoft Store, then re-run uninstall.bat.
exit /b 1

:run
%PYCMD% "%~dp0uninstall.py" %*
exit /b %errorlevel%
