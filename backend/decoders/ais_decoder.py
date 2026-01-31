"""
AIS Decoder - Automatic Identification System für Schiffsverfolgung.
Frequenzen: 161.975 MHz (Kanal A), 162.025 MHz (Kanal B)
"""
import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable, Dict, Any, List
import math

sys.path.append(str(Path(__file__).parent.parent))

# Optional: pyais für echtes AIS-Decoding
try:
    from pyais import decode
    from pyais.stream import TCPConnection
    PYAIS_AVAILABLE = True
except ImportError:
    PYAIS_AVAILABLE = False
    print("Hinweis: pyais nicht installiert, verwende Simulation für AIS")


class AISDecoder:
    """
    AIS Decoder für Schiffsverfolgung.
    Empfängt auf 161.975 MHz und 162.025 MHz.
    """
    
    # AIS Schiffstypen
    SHIP_TYPES = {
        0: "Unbekannt",
        20: "Flügel-Effekt-Fahrzeug",
        30: "Fischerboot",
        31: "Schlepper",
        32: "Schlepper",
        33: "Baggerschiff",
        34: "Taucharbeiten",
        35: "Militär",
        36: "Segelboot",
        37: "Vergnügungsschiff",
        40: "Hochgeschwindigkeit",
        50: "Lotsenboot",
        51: "Such- und Rettung",
        52: "Schlepper",
        53: "Hafenschlepper",
        54: "Anti-Verschmutzung",
        55: "Strafverfolgung",
        60: "Passagierschiff",
        70: "Frachtschiff",
        80: "Tanker",
        90: "Sonstiges",
    }
    
    # Navigationsstatus
    NAV_STATUS = {
        0: "Unter Motor",
        1: "Vor Anker",
        2: "Nicht manövrierbar",
        3: "Eingeschränkt manövrierfähig",
        4: "Durch Tiefgang eingeschränkt",
        5: "Festgemacht",
        6: "Auf Grund",
        7: "Fischend",
        8: "Unter Segel",
    }
    
    def __init__(self):
        self.running = False
        self.ships_cache: Dict[str, Dict[str, Any]] = {}
        self.on_data_callback: Optional[Callable] = None
        self._reader_task: Optional[asyncio.Task] = None
    
    def set_callback(self, callback: Callable):
        """Setzt Callback für neue Schiffsdaten."""
        self.on_data_callback = callback
    
    async def start(self):
        """Startet den AIS Decoder."""
        if self.running:
            return
        
        self.running = True
        
        # Für echtes AIS würde hier rtl_ais oder ein anderer Decoder starten
        # Für jetzt: Simulation
        self._reader_task = asyncio.create_task(self._simulate_ships())
        print("AIS Decoder gestartet (Simulation)")
    
    async def stop(self):
        """Stoppt den AIS Decoder."""
        self.running = False
        if self._reader_task:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except asyncio.CancelledError:
                pass
        print("AIS Decoder gestoppt.")
    
    async def _simulate_ships(self):
        """Simuliert Schiffsdaten für Tests."""
        import random
        
        # Simulierte Schiffe (z.B. Nordsee/Hamburg)
        base_lat, base_lon = 53.5511, 9.9937  # Hamburg
        
        simulated_ships = [
            {"mmsi": "211234567", "name": "HAMBURG EXPRESS", "type": 70, "dest": "ROTTERDAM"},
            {"mmsi": "218765432", "name": "ELBE PILOT", "type": 51, "dest": "CUXHAVEN"},
            {"mmsi": "244123456", "name": "NORDWIND", "type": 37, "dest": "HELGOLAND"},
            {"mmsi": "305123456", "name": "CARIBBEAN STAR", "type": 60, "dest": "SOUTHAMPTON"},
            {"mmsi": "219876543", "name": "BALTIC FERRY", "type": 60, "dest": "COPENHAGEN"},
            {"mmsi": "211111111", "name": "FISCHER I", "type": 30, "dest": "HAMBURG"},
            {"mmsi": "247123456", "name": "TANKER NORD", "type": 80, "dest": "BREMERHAVEN"},
        ]
        
        # Initialisiere Positionen
        ship_positions = []
        for i, ship in enumerate(simulated_ships):
            angle = (i / len(simulated_ships)) * 2 * math.pi
            radius = 0.1 + random.random() * 0.3
            ship_positions.append({
                "lat": base_lat + radius * math.sin(angle),
                "lon": base_lon + radius * math.cos(angle),
                "course": random.uniform(0, 360),
                "speed": random.uniform(5, 20),
            })
        
        t = 0
        while self.running:
            for i, ship in enumerate(simulated_ships):
                pos = ship_positions[i]
                
                # Bewegung simulieren
                speed_kmh = pos["speed"] * 1.852  # Knoten zu km/h
                distance = speed_kmh / 3600 * 0.2  # Distanz in 200ms
                
                # In Grad umrechnen (vereinfacht)
                dlat = distance * math.cos(math.radians(pos["course"])) / 111
                dlon = distance * math.sin(math.radians(pos["course"])) / (111 * math.cos(math.radians(pos["lat"])))
                
                pos["lat"] += dlat
                pos["lon"] += dlon
                
                # Kurs leicht ändern
                pos["course"] = (pos["course"] + random.uniform(-2, 2)) % 360
                
                # Geschwindigkeit leicht ändern
                pos["speed"] = max(0, min(25, pos["speed"] + random.uniform(-0.5, 0.5)))
                
                data = {
                    "mmsi": ship["mmsi"],
                    "name": ship["name"],
                    "callsign": f"D{ship['mmsi'][2:6]}",
                    "ship_type": ship["type"],
                    "ship_type_name": self.SHIP_TYPES.get(ship["type"], "Unbekannt"),
                    "lat": pos["lat"],
                    "lon": pos["lon"],
                    "speed": round(pos["speed"], 1),
                    "course": round(pos["course"], 1),
                    "heading": round(pos["course"], 1),
                    "destination": ship["dest"],
                    "status": 0,
                    "status_name": self.NAV_STATUS.get(0, "Unbekannt"),
                }
                
                self.ships_cache[ship["mmsi"]] = data
                
                if self.on_data_callback:
                    await self.on_data_callback(data)
            
            t += 1
            await asyncio.sleep(0.2)  # 5 FPS
    
    def get_ship_count(self) -> int:
        """Gibt Anzahl der aktuell getrackten Schiffe zurück."""
        return len(self.ships_cache)
    
    @staticmethod
    def get_ship_type_name(type_code: int) -> str:
        """Gibt Schiffstyp-Name zurück."""
        return AISDecoder.SHIP_TYPES.get(type_code, "Unbekannt")
    
    @staticmethod
    def get_nav_status_name(status_code: int) -> str:
        """Gibt Navigationsstatus-Name zurück."""
        return AISDecoder.NAV_STATUS.get(status_code, "Unbekannt")
