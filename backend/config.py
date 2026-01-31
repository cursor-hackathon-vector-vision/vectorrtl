"""
Konfiguration für die RTL-SDR Web App.
Frequenzbereiche und Einstellungen für ADS-B, AIS und Wetterdaten.
"""
from pathlib import Path

# Basis-Verzeichnis
BASE_DIR = Path(__file__).resolve().parent.parent

# RTL-SDR Einstellungen
SAMPLE_RATE = 2.4e6  # Hz
GAIN = "auto"
FREQ_CORRECTION_PPM = 0

# Frequenzbereiche (MHz)
FREQUENCIES = {
    "adsb": {
        "name": "ADS-B (Flugzeuge)",
        "frequency_mhz": 1090.0,
        "description": "Automatic Dependent Surveillance-Broadcast",
        "sample_rate": 2.4e6,
    },
    "ais": {
        "name": "AIS (Schiffe)",
        "frequencies_mhz": [161.975, 162.025],  # AIS Kanal A und B
        "description": "Automatic Identification System",
        "sample_rate": 2.4e6,
    },
    "noaa": {
        "name": "NOAA Wettersatelliten",
        "frequencies_mhz": [137.1, 137.5, 137.62],  # NOAA 15, 18, 19
        "description": "Wettersatellitenbilder (APT)",
        "sample_rate": 2.4e6,
    },
}

# Datenbank
DATABASE_URL = f"sqlite+aiosqlite:///{BASE_DIR / 'data' / 'sdr_data.db'}"
DATA_RETENTION_DAYS = 7  # Daten für 1 Woche speichern

# WebSocket
WEBSOCKET_UPDATE_FPS = 5  # 5 FPS Aktualisierung
WEBSOCKET_UPDATE_INTERVAL = 1.0 / WEBSOCKET_UPDATE_FPS  # 200ms

# dump1090 Integration
DUMP1090_PATH = BASE_DIR / "adsb" / "dump1090.exe"
DUMP1090_HOST = "127.0.0.1"
DUMP1090_PORT = 30003  # SBS-1 BaseStation Format
DUMP1090_JSON_PORT = 8080  # JSON Interface

# AIS Empfänger (echte Daten, keine Simulation)
AIS_ENABLED = True
AIS_TCP_HOST = "127.0.0.1"
AIS_TCP_PORT = 5010  # AIS-catcher: -S 5010 -S json_full
AIS_CATCHER_PATH = BASE_DIR / "ais" / "AIS-catcher.exe"
RTL_AIS_PATH = BASE_DIR / "ais" / "rtl_ais.exe"
AIS_STALE_MINUTES = 15  # Schiffe älter als X Min. aus Liste entfernen

# NOAA Decoder
NOAA_ENABLED = True
