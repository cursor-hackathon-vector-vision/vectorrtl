# RTL-SDR Web App - Flugzeug-, Schiffs- und Wetter-Tracker

Eine Echtzeit-Webanwendung zur Visualisierung von RTL-SDR Daten auf einer interaktiven Karte.

## Features

- **ADS-B Tracking (1090 MHz)** - Flugzeuge in Echtzeit auf der Karte
- **AIS Tracking (161.975/162.025 MHz)** - Schiffe verfolgen
- **NOAA Wettersatelliten (137 MHz)** - Satelliten-Überflüge und Signalstärke
- **Live-Karte** mit Leaflet/OpenStreetMap
- **5 FPS Aktualisierung** über WebSocket
- **1 Woche Datenspeicherung** in SQLite
- **Spektrum-Visualisierung**

## Frequenzbereiche

| Signal | Frequenz | Beschreibung |
|--------|----------|--------------|
| ADS-B | 1090 MHz | Flugzeugverfolgung |
| AIS Kanal A | 161.975 MHz | Schiffsverfolgung |
| AIS Kanal B | 162.025 MHz | Schiffsverfolgung |
| NOAA 15 | 137.62 MHz | Wettersatellit |
| NOAA 18 | 137.5125 MHz | Wettersatellit |
| NOAA 19 | 137.1 MHz | Wettersatellit |

## Installation

### Voraussetzungen

- Python 3.10+
- Node.js 18+
- RTL-SDR USB-Dongle mit Zadig-Treiber

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Schnellstart (komplett)

1. **Einmalig AIS für Schiffe einrichten** (optional):
   ```bash
   install_ais.bat
   ```
   Lädt AIS-catcher von GitHub und legt es in `ais/` ab.

2. **Alles starten:**
   ```bash
   start_all.bat
   ```
   Startet Backend (inkl. automatischem AIS-catcher, falls `ais/AIS-catcher.exe` vorhanden), Frontend und öffnet den Browser.

- **Flugzeuge:** Live von OpenSky Network (kein RTL-SDR nötig).
- **Schiffe:** Nur Live – wenn AIS-catcher läuft (RTL-SDR auf 162 MHz), startet das Backend AIS-catcher automatisch, sofern installiert.

## Nutzung

1. **Backend starten**: `start_backend.bat` (Port 8000)
2. **Frontend starten**: `start_frontend.bat` (Port 3000)
3. **Browser öffnen**: http://localhost:3000

## Architektur

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   RTL-SDR       │────▶│   Backend       │────▶│   Frontend      │
│   (dump1090)    │     │   (FastAPI)     │     │   (React)       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                              │ WebSocket
                              │ 5 FPS
                              ▼
                        ┌─────────────────┐
                        │   SQLite DB     │
                        │   (1 Woche)     │
                        └─────────────────┘
```

## API Endpoints

| Endpoint | Beschreibung |
|----------|--------------|
| `GET /api/aircraft` | Aktuelle Flugzeuge |
| `GET /api/aircraft/history` | Historische Daten |
| `GET /api/ships` | Aktuelle Schiffe |
| `GET /api/ships/history` | Historische Daten |
| `GET /api/weather` | Wetterdaten & Überflüge |
| `GET /api/stats` | Statistiken |
| `WS /ws` | WebSocket für Live-Updates |

## Projektstruktur

```
curer-01/
├── backend/
│   ├── main.py              # FastAPI Server
│   ├── config.py            # Konfiguration
│   ├── database.py          # SQLAlchemy Models
│   ├── decoders/
│   │   ├── adsb_decoder.py  # ADS-B (dump1090)
│   │   ├── ais_decoder.py   # AIS Decoder
│   │   └── noaa_decoder.py  # NOAA Decoder
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Haupt-App
│   │   └── components/
│   │       ├── AircraftList.jsx
│   │       ├── ShipList.jsx
│   │       ├── WeatherPanel.jsx
│   │       ├── StatsPanel.jsx
│   │       └── SpectrumChart.jsx
│   └── package.json
├── adsb/                    # dump1090 (ADS-B)
├── ais/                     # AIS-catcher (nach install_ais.bat)
├── scripts/
│   └── download_ais_catcher.py
├── data/                    # SQLite Datenbank
├── install_ais.bat          # Einmalig: AIS-catcher installieren
├── start_all.bat
├── start_backend.bat
└── start_frontend.bat
```

## Karten-Legende

- 🔵 **Blau** - Flugzeuge (ADS-B)
- 🟢 **Grün** - Schiffe (AIS Standard)
- 🟠 **Orange** - Frachtschiffe
- 🔴 **Rot** - Tanker
- 🟣 **Lila** - NOAA Satelliten

## Fehlerbehebung

### Kein RTL-SDR Gerät gefunden
1. Zadig mit WinUSB installieren
2. USB-Dongle neu anstecken
3. `rtl_test.exe` ausführen

### WebSocket verbindet nicht
- Prüfe ob Backend läuft (Port 8000)
- Firewall-Einstellungen prüfen

### Keine Flugzeuge sichtbar
- ADS-B Antenne anschließen (1090 MHz)
- Standort: Freie Sicht zum Himmel nötig
- dump1090 separat testen: `adsb\dump1090.exe --interactive`

## Lizenz

MIT License
