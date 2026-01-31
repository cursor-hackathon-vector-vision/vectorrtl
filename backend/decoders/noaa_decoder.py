"""
NOAA Wetter-Decoder - Empfängt Wettersatellitenbilder.
Frequenzen: 137.1 MHz (NOAA 19), 137.5 MHz (NOAA 18), 137.62 MHz (NOAA 15)
"""
import asyncio
import sys
import math
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Callable, Dict, Any, List

sys.path.append(str(Path(__file__).parent.parent))
from config import BASE_DIR


class NOAADecoder:
    """
    NOAA APT Decoder für Wettersatellitenbilder.
    NOAA 15: 137.62 MHz
    NOAA 18: 137.5125 MHz  
    NOAA 19: 137.1 MHz
    """
    
    # NOAA Satelliten-Frequenzen und TLE-Daten
    SATELLITES = {
        "NOAA 15": {
            "frequency_mhz": 137.62,
            "norad_id": 25338,
            "description": "Polar-orbitierender Wettersatellit",
        },
        "NOAA 18": {
            "frequency_mhz": 137.5125,
            "norad_id": 28654,
            "description": "Polar-orbitierender Wettersatellit",
        },
        "NOAA 19": {
            "frequency_mhz": 137.1,
            "norad_id": 33591,
            "description": "Polar-orbitierender Wettersatellit",
        },
    }
    
    def __init__(self):
        self.running = False
        self.on_data_callback: Optional[Callable] = None
        self._reader_task: Optional[asyncio.Task] = None
        self.weather_cache: Dict[str, Dict[str, Any]] = {}
        self.images_dir = BASE_DIR / "data" / "weather_images"
        self.images_dir.mkdir(parents=True, exist_ok=True)
    
    def set_callback(self, callback: Callable):
        """Setzt Callback für neue Wetterdaten."""
        self.on_data_callback = callback
    
    async def start(self):
        """Startet den NOAA Decoder."""
        if self.running:
            return
        
        self.running = True
        self._reader_task = asyncio.create_task(self._monitor_satellites())
        print("NOAA Decoder gestartet")
    
    async def stop(self):
        """Stoppt den NOAA Decoder."""
        self.running = False
        if self._reader_task:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except asyncio.CancelledError:
                pass
        print("NOAA Decoder gestoppt.")
    
    async def _monitor_satellites(self):
        """Überwacht NOAA Satelliten-Überflüge (simuliert)."""
        # Für echte Implementierung würde hier:
        # 1. TLE-Daten von celestrak.org laden
        # 2. Überflüge mit skyfield berechnen
        # 3. Bei Überflug RTL-SDR auf Frequenz abstimmen
        # 4. APT-Signal dekodieren mit apt-decoder
        
        t = 0
        while self.running:
            # Simuliere Satelliten-Überflüge
            for sat_name, sat_info in self.SATELLITES.items():
                # Simuliere Signalstärke (variiert mit Elevation)
                elevation = 45 + 30 * math.sin(t * 0.01 + hash(sat_name) % 100)
                signal_strength = -80 + elevation * 0.5  # dB
                
                # Nur "aktiv" wenn Signal stark genug
                if signal_strength > -60:
                    data = {
                        "satellite": sat_name,
                        "frequency_mhz": sat_info["frequency_mhz"],
                        "signal_strength": round(signal_strength, 1),
                        "elevation": round(elevation, 1),
                        "azimuth": round((t * 2 + hash(sat_name)) % 360, 1),
                        "status": "receiving" if signal_strength > -50 else "weak",
                        "description": sat_info["description"],
                    }
                    
                    self.weather_cache[sat_name] = data
                    
                    if self.on_data_callback:
                        await self.on_data_callback(data)
            
            t += 1
            await asyncio.sleep(1.0)  # Langsamer Update für Wetter
    
    def get_next_passes(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Berechnet die nächsten Satelliten-Überflüge (simuliert)."""
        passes = []
        now = datetime.utcnow()
        
        for sat_name, sat_info in self.SATELLITES.items():
            # Simuliere 3-4 Überflüge pro Tag pro Satellit
            for i in range(4):
                pass_start = now + timedelta(hours=i * 6 + hash(sat_name) % 3)
                passes.append({
                    "satellite": sat_name,
                    "frequency_mhz": sat_info["frequency_mhz"],
                    "pass_start": pass_start.isoformat(),
                    "pass_end": (pass_start + timedelta(minutes=15)).isoformat(),
                    "max_elevation": 45 + (hash(sat_name + str(i)) % 40),
                    "direction": "N→S" if i % 2 == 0 else "S→N",
                })
        
        # Sortiere nach Startzeit
        passes.sort(key=lambda x: x["pass_start"])
        return passes[:12]  # Nächste 12 Überflüge
    
    def get_satellite_info(self) -> Dict[str, Any]:
        """Gibt Satelliten-Informationen zurück."""
        return {
            "satellites": self.SATELLITES,
            "active_count": len(self.weather_cache),
            "images_dir": str(self.images_dir),
        }
