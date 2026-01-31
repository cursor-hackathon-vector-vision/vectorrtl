@echo off
echo ========================================
echo  RTL-SDR Web App - Backend starten
echo ========================================
echo.

cd /d "%~dp0"

REM Prüfe ob Python installiert ist
python --version >nul 2>&1
if errorlevel 1 (
    echo Fehler: Python nicht gefunden!
    echo Bitte installiere Python 3.10+ von https://python.org
    pause
    exit /b 1
)

REM Prüfe/Installiere Backend-Abhängigkeiten
echo Prüfe Abhängigkeiten...
pip install -r backend\requirements.txt --quiet

echo.
echo Starte Backend-Server auf http://localhost:8000
echo.

cd backend
python main.py

pause
