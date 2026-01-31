@echo off
chcp 65001 >nul
echo ========================================
echo  RTL-SDR Web App - Alles starten
echo ========================================
echo.

cd /d "%~dp0"

REM Optional: AIS-catcher fehlt -> einmalig install_ais.bat ausfuehren
if not exist "ais\AIS-catcher.exe" (
    echo [Hinweis] AIS-catcher fehlt - fuer Schiffsdaten einmalig: install_ais.bat
    echo.
)

REM Starte Backend in neuem Fenster
start "RTL-SDR Backend" cmd /k "call start_backend.bat"

REM Warte kurz
timeout /t 3 /nobreak >nul

REM Starte Frontend in neuem Fenster
start "RTL-SDR Frontend" cmd /k "call start_frontend.bat"

REM Warte bis Server bereit
timeout /t 5 /nobreak >nul

REM Öffne Browser
echo Öffne Browser...
start http://localhost:3000

echo.
echo ========================================
echo  Backend: http://localhost:8000
echo  Frontend: http://localhost:3000
echo ========================================
echo.
echo Drücke eine Taste zum Beenden beider Server...
pause

REM Beende beide Prozesse
taskkill /FI "WINDOWTITLE eq RTL-SDR Backend*" >nul 2>&1
taskkill /FI "WINDOWTITLE eq RTL-SDR Frontend*" >nul 2>&1
