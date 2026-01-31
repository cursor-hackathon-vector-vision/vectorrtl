@echo off
echo ========================================
echo  RTL-SDR Web App - Frontend starten
echo ========================================
echo.

cd /d "%~dp0\frontend"

REM Prüfe ob Node.js installiert ist
node --version >nul 2>&1
if errorlevel 1 (
    echo Fehler: Node.js nicht gefunden!
    echo Bitte installiere Node.js 18+ von https://nodejs.org
    pause
    exit /b 1
)

REM Installiere Abhängigkeiten falls nötig
if not exist "node_modules" (
    echo Installiere npm-Abhängigkeiten...
    call npm install
)

echo.
echo Starte Frontend auf http://localhost:3000
echo.

call npm run dev

pause
