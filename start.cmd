@echo off
cd /d "%~dp0"
echo CryptoSphere - http://127.0.0.1:5000
".venv\Scripts\python.exe" app.py
if errorlevel 1 pause
