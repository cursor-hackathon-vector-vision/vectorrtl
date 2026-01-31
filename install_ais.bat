@echo off
chcp 65001 >nul
echo ============================================
echo  AIS-catcher installieren (fuer Schiffe)
echo ============================================
echo.

cd /d "%~dp0"

if exist "ais\AIS-catcher.exe" (
    echo AIS-catcher ist bereits installiert.
    goto :done
)

echo Lade AIS-catcher von GitHub herunter...
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo Fehler: Python nicht gefunden.
    echo Bitte Python von https://python.org installieren.
    pause
    exit /b 1
)

pip show httpx >nul 2>&1
if errorlevel 1 (
    echo Installiere httpx...
    pip install httpx --quiet
)

python scripts\download_ais_catcher.py
if errorlevel 1 (
    echo.
    echo Download fehlgeschlagen. Bitte manuell:
    echo   1. https://github.com/jvde-github/AIS-catcher/releases oeffnen
    echo   2. AIS-catcher_win64.zip herunterladen
    echo   3. In den Ordner "ais" entpacken
    pause
    exit /b 1
)

:done
echo.
echo Fertig. Backend starten mit: start_backend.bat
echo Oder alles starten mit: start_all.bat
echo.
pause
