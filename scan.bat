@echo off
chcp 65001 >nul
set PATH=%~dp0;%PATH%
python "%~dp0scan_and_report.py" %*
