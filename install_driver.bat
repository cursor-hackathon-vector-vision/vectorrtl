@echo off
chcp 65001 >nul
echo ============================================
echo  RTL-SDR v4 - USB-Treiber installieren
echo ============================================
echo.
echo Zadig wird jetzt gestartet.
echo.
echo WICHTIG - Folge diesen Schritten:
echo.
echo   1. Klicke oben auf "Options" und dann "List All Devices"
echo.
echo   2. Wähle im Dropdown:
echo      "Bulk-In, Interface (Interface 0)"
echo      ODER "RTL2838" / "RTL-SDR"
echo.
echo   3. Rechts neben dem grünen Pfeil muss "WinUSB" stehen
echo      (falls nicht, mit den Pfeilen ändern)
echo.
echo   4. Klicke auf "Replace Driver" oder "Install Driver"
echo.
echo   5. Warte bis "Driver Installation: SUCCESS" erscheint
echo.
echo   6. Schließe Zadig und stecke den USB-Stecker
echo      kurz ab und wieder an
echo.
echo ============================================
echo.
pause
start "" "%~dp0zadig.exe"
