@echo off
chcp 65001 >nul
title PMS prototype - Demo (dong cua so nay hoac dong moi tab localhost de tat app)
cd /d "%~dp0"
"%~dp0backend\.venv\Scripts\python.exe" "%~dp0scripts\launcher.py"
if errorlevel 1 pause
