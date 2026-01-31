"""
ADS-B-Empfänger - Hybrid: Lokal (dump1090) oder API-Fallback (adsb.fi).
Priorität: 1. Lokales dump1090 → 2. adsb.fi API (wenn dump1090 nicht verfügbar)
"""
import asyncio
import json
import sys
import httpx
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).parent))

from config import BASE_DIR

# Konfiguration
DUMP1090_HOST = "127.0.0.1"
DUMP1090_SBS_PORT = 30003
ADSB_STALE_SECONDS = 60

# adsb.fi Open Data API (kostenlos)
# v3 endpoint: /v3/lat/[lat]/lon/[lon]/dist/[dist] - dist in nautical miles (max 250)
ADSBFI_API_BASE = "https://opendata.adsb.fi/api/v2"
# Standort: Mitte Deutschland, 250 NM Radius (~463 km)
ADSBFI_LAT = 51.0
ADSBFI_LON = 10.0
ADSBFI_DIST = 250  # nautical miles

# Pfade
DUMP1090_PATH = BASE_DIR / "adsb" / "dump1090.exe"


class ADSBReceiver:
    """
    Hybrid ADS-B-Empfänger:
    1. Versucht zuerst lokales dump1090 (SBS Port 30003)
    2. Fällt automatisch auf adsb.fi API zurück wenn dump1090 nicht verfügbar
    """

    def __init__(self):
        self.aircraft: Dict[str, Dict[str, Any]] = {}
        self._running = False
        self._reader_task: Optional[asyncio.Task] = None
        self._connected = False
        self._source = None  # "sbs" | "api" | None
        self._messages_received = 0
        self._use_api_fallback = False
        self._dump1090_failed_count = 0

    def get_aircraft(self) -> list:
        """Aktuelle Flugzeuge (nur mit Position)."""
        self._remove_stale()
        return [a for a in self.aircraft.values() if a.get("lat") is not None and a.get("lon") is not None]

    def get_aircraft_dict(self) -> dict:
        self._remove_stale()
        return dict(self.aircraft)

    def get_aircraft_count(self) -> int:
        return len(self.get_aircraft())

    def is_connected(self) -> bool:
        return self._connected

    def get_source(self) -> Optional[str]:
        return self._source

    def get_messages_received(self) -> int:
        return self._messages_received

    def _remove_stale(self):
        """Entfernt veraltete Flugzeuge."""
        cutoff = datetime.utcnow() - timedelta(seconds=ADSB_STALE_SECONDS)
        stale = []
        for icao, ac in self.aircraft.items():
            try:
                ts = datetime.fromisoformat(ac.get("timestamp", ""))
                if ts < cutoff:
                    stale.append(icao)
            except Exception:
                stale.append(icao)
        for icao in stale:
            del self.aircraft[icao]

    def _parse_sbs_message(self, line: str):
        """
        Parst eine SBS-1 BaseStation Nachricht.
        Format: MSG,<type>,<session>,<aircraft>,<hex>,<flight>,<date>,<time>,<date>,<time>,<callsign>,<altitude>,<speed>,<track>,<lat>,<lon>,<vrate>,<squawk>,<alert>,<emergency>,<spi>,<ground>
        """
        parts = line.strip().split(",")
        if len(parts) < 11 or parts[0] != "MSG":
            return

        msg_type = parts[1]
        icao = parts[4].upper()
        
        if not icao or len(icao) != 6:
            return

        self._messages_received += 1
        now = datetime.utcnow()
        
        # Existierendes Flugzeug holen oder neu erstellen
        if icao not in self.aircraft:
            self.aircraft[icao] = {
                "icao": icao,
                "type": "aircraft",
                "timestamp": now.isoformat(),
            }
        
        ac = self.aircraft[icao]
        ac["timestamp"] = now.isoformat()

        # MSG Typen:
        # 1 = ES Identification (callsign)
        # 2 = ES Surface Position
        # 3 = ES Airborne Position
        # 4 = ES Airborne Velocity
        # 5 = Surveillance Alt
        # 6 = Surveillance ID
        # 7 = Air-to-Air
        # 8 = All Call Reply

        try:
            # Callsign (Index 10)
            if len(parts) > 10 and parts[10].strip():
                ac["callsign"] = parts[10].strip()

            # Altitude (Index 11) - in feet
            if len(parts) > 11 and parts[11].strip():
                ac["altitude"] = int(parts[11])

            # Ground Speed (Index 12) - in knots
            if len(parts) > 12 and parts[12].strip():
                ac["speed"] = int(float(parts[12]))

            # Track/Heading (Index 13)
            if len(parts) > 13 and parts[13].strip():
                ac["heading"] = float(parts[13])

            # Latitude (Index 14)
            if len(parts) > 14 and parts[14].strip():
                ac["lat"] = round(float(parts[14]), 6)

            # Longitude (Index 15)
            if len(parts) > 15 and parts[15].strip():
                ac["lon"] = round(float(parts[15]), 6)

            # Vertical Rate (Index 16) - ft/min
            if len(parts) > 16 and parts[16].strip():
                ac["vertical_rate"] = int(parts[16])

            # Squawk (Index 17)
            if len(parts) > 17 and parts[17].strip():
                ac["squawk"] = parts[17].strip()

            # On Ground (Index 21)
            if len(parts) > 21 and parts[21].strip():
                ac["on_ground"] = parts[21].strip() == "-1"

        except (ValueError, IndexError):
            pass

    async def _read_sbs(self):
        """Verbindet zu dump1090 SBS Port und liest Nachrichten."""
        while self._running:
            try:
                reader, writer = await asyncio.open_connection(DUMP1090_HOST, DUMP1090_SBS_PORT)
                self._connected = True
                self._source = "sbs"
                self._dump1090_failed_count = 0
                print(f"[ADS-B] Verbunden mit dump1090 SBS {DUMP1090_HOST}:{DUMP1090_SBS_PORT}", flush=True)
                
                try:
                    while self._running:
                        line = await asyncio.wait_for(reader.readline(), timeout=60.0)
                        if not line:
                            break
                        self._parse_sbs_message(line.decode("utf-8", errors="ignore"))
                except asyncio.TimeoutError:
                    pass
                except asyncio.CancelledError:
                    break
                finally:
                    writer.close()
                    await writer.wait_closed()
                    
            except (ConnectionRefusedError, OSError) as e:
                self._connected = False
                self._source = None
                self._dump1090_failed_count += 1
                
                # Nach 3 fehlgeschlagenen Versuchen auf API wechseln
                if self._dump1090_failed_count >= 3 and not self._use_api_fallback:
                    print("[ADS-B] dump1090 nicht erreichbar - wechsle zu adsb.fi API", flush=True)
                    self._use_api_fallback = True
                    # Starte API-Fallback Task
                    asyncio.create_task(self._fetch_api())
                    return
                
                if self._running:
                    await asyncio.sleep(5)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._connected = False
                self._source = None
                print(f"[ADS-B] Fehler: {e}", flush=True)
                await asyncio.sleep(5)
        
        self._connected = False
        self._source = None

    async def _fetch_api(self):
        """Holt ADS-B Daten von adsb.fi Open Data API."""
        print("[ADS-B] Starte adsb.fi API...", flush=True)
        
        headers = {
            "User-Agent": "RTL-SDR-Tracker/4.1 (Educational Project)",
            "Accept": "application/json",
        }
        
        while self._running and self._use_api_fallback:
            try:
                async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
                    # adsb.fi Open Data v2 endpoint für geographische Abfrage
                    url = f"https://opendata.adsb.fi/api/v2/lat/{ADSBFI_LAT}/lon/{ADSBFI_LON}/dist/{ADSBFI_DIST}"
                    response = await client.get(url)
                    
                    if response.status_code == 200:
                        data = response.json()
                        # API gibt Flugzeuge unter "aircraft" zurück (nicht "ac")
                        aircraft_list = data.get("aircraft", data.get("ac", []))
                        
                        self._connected = True
                        self._source = "api"
                        now = datetime.utcnow()
                        
                        new_count = 0
                        for ac_data in aircraft_list:
                            icao = ac_data.get("hex", "").upper()
                            if not icao:
                                continue
                            
                            self._messages_received += 1
                            lat = ac_data.get("lat")
                            lon = ac_data.get("lon")
                            
                            # Nur Flugzeuge mit Position
                            if lat is None or lon is None:
                                continue
                            
                            # Altitude verarbeiten ("ground" oder Zahl)
                            alt_baro = ac_data.get("alt_baro")
                            altitude = None
                            on_ground = False
                            if alt_baro == "ground":
                                on_ground = True
                                altitude = 0
                            elif isinstance(alt_baro, (int, float)):
                                altitude = int(alt_baro)
                            
                            ac = {
                                "icao": icao,
                                "callsign": ac_data.get("flight", "").strip() or None,
                                "lat": round(lat, 6),
                                "lon": round(lon, 6),
                                "altitude": altitude,
                                "speed": ac_data.get("gs"),
                                "heading": ac_data.get("track"),
                                "vertical_rate": ac_data.get("baro_rate"),
                                "squawk": ac_data.get("squawk"),
                                "on_ground": on_ground,
                                "timestamp": now.isoformat(),
                                "type": "aircraft",
                            }
                            self.aircraft[icao] = ac
                            new_count += 1
                        
                        # Entferne alte Flugzeuge
                        self._remove_stale()
                        print(f"[ADS-B] {new_count} Flugzeuge via API", flush=True)
                        
                    elif response.status_code == 429:
                        print("[ADS-B] API Rate-Limit - warte 60s...", flush=True)
                        await asyncio.sleep(60)
                        continue
                    else:
                        print(f"[ADS-B] API Fehler: {response.status_code}", flush=True)
                        self._connected = False
                        
            except Exception as e:
                print(f"[ADS-B] API Fehler: {e}", flush=True)
                self._connected = False
            
            # Alle 30 Sekunden aktualisieren (Rate-Limit freundlich)
            await asyncio.sleep(30)
        
        self._connected = False
        self._source = None

    async def start(self, use_api: bool = False):
        """Startet ADS-B-Empfang (dump1090 oder API)."""
        if self._running:
            return
        
        self._running = True
        self._use_api_fallback = use_api
        
        if use_api:
            self._reader_task = asyncio.create_task(self._fetch_api())
            print("[ADS-B] ADS-B-Empfaenger gestartet (adsb.fi API)", flush=True)
        else:
            self._reader_task = asyncio.create_task(self._read_sbs())
            print("[ADS-B] ADS-B-Empfaenger gestartet (versuche dump1090, Fallback: API)", flush=True)

    async def stop(self):
        self._running = False
        if self._reader_task:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except asyncio.CancelledError:
                pass
        self._connected = False
        self._source = None
        print("[ADS-B] ADS-B-Empfaenger gestoppt.", flush=True)
