"""
ADS-B Decoder - Verbindet mit dump1090 für Flugzeugverfolgung.
Frequenz: 1090 MHz
"""
import asyncio
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable, Dict, Any
import httpx

sys.path.append(str(Path(__file__).parent.parent))
from config import DUMP1090_PATH, DUMP1090_HOST, DUMP1090_PORT, DUMP1090_JSON_PORT, BASE_DIR


class ADSBDecoder:
    """
    ADS-B Decoder mit dump1090 Integration.
    Empfängt Flugzeugdaten auf 1090 MHz.
    """
    
    def __init__(self):
        self.process: Optional[subprocess.Popen] = None
        self.running = False
        self.aircraft_cache: Dict[str, Dict[str, Any]] = {}
        self.on_data_callback: Optional[Callable] = None
        self._reader_task: Optional[asyncio.Task] = None
    
    def set_callback(self, callback: Callable):
        """Setzt Callback für neue Flugzeugdaten."""
        self.on_data_callback = callback
    
    async def start(self):
        """Startet dump1090 und beginnt mit dem Empfang."""
        if self.running:
            return
        
        # dump1090 starten
        dump1090_exe = DUMP1090_PATH
        if not dump1090_exe.exists():
            print(f"Warnung: dump1090 nicht gefunden: {dump1090_exe}")
            print("Versuche Fallback auf simulierte Daten...")
            self.running = True
            self._reader_task = asyncio.create_task(self._simulate_aircraft())
            return
        
        try:
            self.process = subprocess.Popen(
                [str(dump1090_exe), "--net", "--quiet"],
                cwd=str(dump1090_exe.parent),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.running = True
            print(f"dump1090 gestartet (PID: {self.process.pid})")
            
            # Warte kurz, dann starte Reader
            await asyncio.sleep(2)
            self._reader_task = asyncio.create_task(self._read_sbs_data())
            
        except Exception as e:
            print(f"Fehler beim Starten von dump1090: {e}")
            self.running = True
            self._reader_task = asyncio.create_task(self._simulate_aircraft())
    
    async def stop(self):
        """Stoppt dump1090 und den Reader."""
        self.running = False
        if self._reader_task:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except asyncio.CancelledError:
                pass
        
        if self.process:
            self.process.terminate()
            self.process = None
        print("ADS-B Decoder gestoppt.")
    
    async def _read_sbs_data(self):
        """Liest SBS-1 BaseStation Format von dump1090."""
        try:
            reader, writer = await asyncio.open_connection(
                DUMP1090_HOST, DUMP1090_PORT
            )
            print(f"Verbunden mit dump1090 SBS auf {DUMP1090_HOST}:{DUMP1090_PORT}")
            
            while self.running:
                line = await reader.readline()
                if not line:
                    await asyncio.sleep(0.1)
                    continue
                
                try:
                    data = self._parse_sbs_message(line.decode().strip())
                    if data and self.on_data_callback:
                        await self.on_data_callback(data)
                except Exception as e:
                    pass  # Ignoriere Parse-Fehler
            
            writer.close()
            await writer.wait_closed()
            
        except ConnectionRefusedError:
            print("dump1090 SBS-Port nicht erreichbar, verwende JSON-API...")
            await self._read_json_data()
        except Exception as e:
            print(f"SBS Reader Fehler: {e}")
    
    async def _read_json_data(self):
        """Liest JSON-Daten von dump1090 HTTP-Interface."""
        url = f"http://{DUMP1090_HOST}:{DUMP1090_JSON_PORT}/data/aircraft.json"
        
        async with httpx.AsyncClient() as client:
            while self.running:
                try:
                    response = await client.get(url, timeout=5.0)
                    if response.status_code == 200:
                        data = response.json()
                        for ac in data.get("aircraft", []):
                            aircraft_data = self._parse_json_aircraft(ac)
                            if aircraft_data and self.on_data_callback:
                                await self.on_data_callback(aircraft_data)
                except Exception as e:
                    pass
                
                await asyncio.sleep(0.2)  # 5 FPS
    
    async def _simulate_aircraft(self):
        """Simuliert Flugzeugdaten für Tests ohne echte Hardware."""
        import random
        import math
        
        # Simulierte Flugzeuge um einen Punkt (z.B. Frankfurt)
        base_lat, base_lon = 50.0379, 8.5622
        simulated = [
            {"icao": "3C6584", "callsign": "DLH123", "lat": base_lat + 0.1, "lon": base_lon + 0.1},
            {"icao": "3C4B26", "callsign": "EWG456", "lat": base_lat - 0.15, "lon": base_lon + 0.2},
            {"icao": "4CA87D", "callsign": "RYR789", "lat": base_lat + 0.2, "lon": base_lon - 0.1},
            {"icao": "A12345", "callsign": "UAL001", "lat": base_lat - 0.05, "lon": base_lon - 0.15},
            {"icao": "AB1234", "callsign": "BAW002", "lat": base_lat + 0.08, "lon": base_lon + 0.25},
        ]
        
        t = 0
        while self.running:
            for i, ac in enumerate(simulated):
                # Bewegung simulieren
                angle = (t * 0.01 + i * 1.2) % (2 * math.pi)
                radius = 0.1 + i * 0.05
                
                data = {
                    "icao": ac["icao"],
                    "callsign": ac["callsign"],
                    "lat": base_lat + radius * math.sin(angle),
                    "lon": base_lon + radius * math.cos(angle),
                    "altitude": 30000 + i * 2000 + int(500 * math.sin(t * 0.05)),
                    "speed": 450 + random.randint(-10, 10),
                    "heading": (angle * 180 / math.pi + 90) % 360,
                    "vertical_rate": int(100 * math.cos(t * 0.1)),
                    "squawk": f"{1200 + i:04d}",
                    "on_ground": False,
                }
                
                if self.on_data_callback:
                    await self.on_data_callback(data)
            
            t += 1
            await asyncio.sleep(0.2)  # 5 FPS
    
    def _parse_sbs_message(self, line: str) -> Optional[Dict[str, Any]]:
        """Parst SBS-1 BaseStation Format."""
        parts = line.split(",")
        if len(parts) < 22 or parts[0] != "MSG":
            return None
        
        msg_type = parts[1]
        icao = parts[4]
        
        if not icao:
            return None
        
        data = {"icao": icao}
        
        # Callsign (MSG Typ 1)
        if parts[10]:
            data["callsign"] = parts[10].strip()
        
        # Position (MSG Typ 3)
        if parts[14] and parts[15]:
            try:
                data["lat"] = float(parts[14])
                data["lon"] = float(parts[15])
            except ValueError:
                pass
        
        # Altitude
        if parts[11]:
            try:
                data["altitude"] = int(parts[11])
            except ValueError:
                pass
        
        # Speed
        if parts[12]:
            try:
                data["speed"] = float(parts[12])
            except ValueError:
                pass
        
        # Heading
        if parts[13]:
            try:
                data["heading"] = float(parts[13])
            except ValueError:
                pass
        
        # Vertical rate
        if parts[16]:
            try:
                data["vertical_rate"] = int(parts[16])
            except ValueError:
                pass
        
        # Squawk
        if parts[17]:
            data["squawk"] = parts[17]
        
        # On ground
        if parts[21]:
            data["on_ground"] = parts[21].strip() == "-1"
        
        return data
    
    def _parse_json_aircraft(self, ac: dict) -> Optional[Dict[str, Any]]:
        """Parst dump1090 JSON Format."""
        if "hex" not in ac:
            return None
        
        return {
            "icao": ac.get("hex", "").upper(),
            "callsign": ac.get("flight", "").strip() if ac.get("flight") else None,
            "lat": ac.get("lat"),
            "lon": ac.get("lon"),
            "altitude": ac.get("altitude") or ac.get("alt_baro"),
            "speed": ac.get("gs"),
            "heading": ac.get("track"),
            "vertical_rate": ac.get("baro_rate"),
            "squawk": ac.get("squawk"),
            "on_ground": ac.get("ground", False),
        }
    
    def get_aircraft_count(self) -> int:
        """Gibt Anzahl der aktuell getrackten Flugzeuge zurück."""
        return len(self.aircraft_cache)
