@echo off
chcp 65001 >nul
echo ============================================
echo  RTL-SDR v4 - Software-Installation
echo ============================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [FEHLER] Python nicht gefunden. Bitte Python von https://www.python.org/downloads/ installieren
    echo          und "Add Python to PATH" aktivieren.
    pause
    exit /b 1
)

echo [1/2] Python-Abhängigkeiten installieren...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [FEHLER] pip install fehlgeschlagen.
    pause
    exit /b 1
)

echo.
echo [2/2] USB-Treiber (Zadig) - manuell:
echo       Falls das RTL-SDR noch nicht erkannt wird:
echo       1. Zadig von https://zadig.akeo.ie/ herunterladen
echo       2. Als Administrator starten, Options - List All Devices
echo       3. RTL-SDR / Bulk-In auswählen, Treiber WinUSB installieren
echo       4. USB-Stecker kurz ab- und wieder anstecken
echo.
echo Installation abgeschlossen. Scan starten mit:
echo   python scan_and_report.py
echo   python scan_and_report.py --quick
echo.
pause
