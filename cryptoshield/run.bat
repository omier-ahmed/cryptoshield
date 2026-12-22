@echo off
title CryptoShield
cd /d "%~dp0"

if not exist "app.py" (
  echo.
  echo The project files were not found next to run.bat.
  echo You probably opened run.bat from inside the zip file.
  echo Right-click CryptoShield.zip, choose "Extract All", then run run.bat from the extracted cryptoshield folder.
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating the Python environment, first run only...
  py -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo Python 3.11 or newer was not found. Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  pause
  exit /b 1
)

echo [2/3] Checking packages, the first run takes a few minutes...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt

echo [3/3] Opening CryptoShield in your browser at http://localhost:8501
echo Keep this window open while you use the app. Close it to stop the app.
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
pause
