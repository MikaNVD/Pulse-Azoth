@echo off
setlocal
cd /d "%~dp0"
title Pulse - ROG Azoth
if exist ".venv\ready" goto launch
echo First start requires Python 3.12 x64 and downloads dependencies from PyPI.
py -3.12 -V >nul 2>nul
if not errorlevel 1 goto make
python -c "import sys; assert sys.version_info[:2]==(3,12)" >nul 2>nul
if not errorlevel 1 goto makepath
echo Python 3.12 is missing. To install it for this account using Windows Package Manager,
choice /m "install Python 3.12 now"
if errorlevel 2 goto missing
winget install -e --id Python.Python.3.12 --scope user --source winget
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" goto localpy
goto missing
:make
py -3.12 -m venv .venv || goto fail
goto deps
:makepath
python -m venv .venv || goto fail
goto deps
:localpy
"%LocalAppData%\Programs\Python\Python312\python.exe" -m venv .venv || goto fail
:deps
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe test.py || goto fail
.venv\Scripts\python.exe -c "import app, mss, rapidocr_onnxruntime, hid, icons" || goto fail
echo ready>.venv\ready
:launch
.venv\Scripts\python.exe app.py
if errorlevel 1 goto fail
exit /b
:missing
echo Install Python 3.12 x64 with the Python launcher from python.org and reopen Start.cmd.
pause
exit /b 1
:fail
echo Setup or launch failed. Check the message above and see README.md.
pause
exit /b 1
