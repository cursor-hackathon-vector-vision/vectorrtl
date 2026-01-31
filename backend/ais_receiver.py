"""
Echter AIS-Empfänger – keine Simulation.
Verbindet mit AIS-catcher (TCP/JSON) oder liest NMEA von rtl_ais (pyais).
"""
import asyncio
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, Callable
sys.path.insert(0, str(Path(__file__).parent))

try:
    from pyais import decode
    PYAIS_AVAILABLE = True
except ImportError:
    PYAIS_AVAILABLE = False

from config import BASE_DIR, AIS_TCP_HOST, AIS_TCP_PORT, AIS_STALE_MINUTES, AIS_CATCHER_PATH, RTL_AIS_PATH

# Schiffstypen für Anzeige (aus ship_data, nur Lookup)
SHIP_TYPES = {
    20: {"name": "Wing in Ground", "category": "special", "color": "#9333ea"},
    30: {"name": "Fischerboot", "category": "fishing", "color": "#06b6d4"},
    31: {"name": "Schlepper", "category": "tug", "color": "#f59e0b"},
    36: {"name": "Segelboot", "category": "sailing", "color": "#10b981"},
    37: {"name": "Yacht", "category": "pleasure", "color": "#8b5cf6"},
    50: {"name": "Lotsenboot", "category": "pilot", "color": "#fbbf24"},
    51: {"name": "SAR Rettung", "category": "sar", "color": "#dc2626"},
    52: {"name": "Schlepper", "category": "tug", "color": "#f59e0b"},
    60: {"name": "Passagierschiff", "category": "passenger", "color": "#3b82f6"},
    69: {"name": "Passagierfähre", "category": "passenger", "color": "#3b82f6"},
    70: {"name": "Frachtschiff", "category": "cargo", "color": "#f97316"},
    74: {"name": "Containerschiff", "category": "cargo", "color": "#f97316"},
    80: {"name": "Tanker", "category": "tanker", "color": "#ef4444"},
    84: {"name": "LNG Tanker", "category": "tanker", "color": "#dc2626"},
    90: {"name": "Sonstiges", "category": "other", "color": "#64748b"},
}

NAV_STATUS = {
    0: {"name": "Under way using engine", "short": "Motorfahrt", "icon": "🚢"},
    1: {"name": "At anchor", "short": "Vor Anker", "icon": "⚓"},
    5: {"name": "Moored", "short": "Festgemacht", "icon": "🔗"},
    7: {"name": "Engaged in fishing", "short": "Fischend", "icon": "🎣"},
    8: {"name": "Under way sailing", "short": "Segelnd", "icon": "⛵"},
}


def get_ship_type_info(code: int) -> dict:
    return SHIP_TYPES.get(code, SHIP_TYPES[90])


def get_nav_status_info(code: int) -> dict:
    return NAV_STATUS.get(code, NAV_STATUS[0])


def _ship_from_ais_message(msg) -> Optional[Dict[str, Any]]:
    """Baut Ship-Dict aus pyais Message (Typ 1,2,3 oder 5)."""
    mmsi = getattr(msg, "mmsi", None)
    if not mmsi:
        return None
    mmsi = str(mmsi)

    now = datetime.utcnow()
    msg_type = getattr(msg, "msg_type", None)

    if msg_type in (1, 2, 3):  # Position Report
        lat = getattr(msg, "lat", None)
        lon = getattr(msg, "lon", None)
        if lat is None or lon is None:
            return None
        sog = getattr(msg, "sog", None)  # Speed over ground (knots)
        cog = getattr(msg, "cog", None)  # Course over ground
        true_heading = getattr(msg, "true_heading", None)
        nav_status = getattr(msg, "nav_status", 0) or 0

        type_info = get_ship_type_info(0)
        status_info = get_nav_status_info(nav_status)

        return {
            "mmsi": mmsi,
            "lat": round(float(lat), 6),
            "lon": round(float(lon), 6),
            "speed": round(float(sog), 1) if sog is not None else None,
            "course": round(float(cog), 1) if cog is not None else None,
            "heading": round(float(true_heading), 1) if true_heading is not None else None,
            "status": nav_status,
            "status_name": status_info["short"],
            "status_icon": status_info["icon"],
            "ship_type_name": type_info["name"],
            "ship_category": type_info["category"],
            "ship_color": type_info["color"],
            "timestamp": now.isoformat(),
            "type": "ship",
        }

    if msg_type == 5:  # Static and Voyage Data
        ship_type = getattr(msg, "ship_type", 0) or 0
        type_info = get_ship_type_info(ship_type)
        name = (getattr(msg, "shipname", None) or "").strip() or None
        callsign = (getattr(msg, "callsign", None) or "").strip() or None
        destination = (getattr(msg, "destination", None) or "").strip() or None

        return {
            "mmsi": mmsi,
            "name": name,
            "callsign": callsign,
            "destination": destination,
            "ship_type": ship_type,
            "ship_type_name": type_info["name"],
            "ship_category": type_info["category"],
            "ship_color": type_info["color"],
            "timestamp": now.isoformat(),
            "type": "ship",
        }

    return None


def _merge_ship(existing: dict, update: dict) -> dict:
    """Merge update in existing ship (position + static)."""
    out = existing.copy() if existing else {}
    for k, v in update.items():
        if v is not None and v != "":
            out[k] = v
    out["timestamp"] = update.get("timestamp", out.get("timestamp"))
    return out


class AISReceiver:
    """
    Liest echte AIS-Daten von:
    - AIS-catcher TCP Server (Port 5010, NMEA oder JSON)
    - oder rtl_ais Subprocess (NMEA auf stdout)
    Keine Simulation.
    """

    def __init__(self):
        self.ships: Dict[str, Dict[str, Any]] = {}
        self._running = False
        self._reader_task: Optional[asyncio.Task] = None
        self._process: Optional[subprocess.Popen] = None
        self._on_update: Optional[Callable[[dict], None]] = None
        self._connected = False
        self._source = None  # "tcp" | "rtl_ais" | None

    def set_on_update(self, callback: Callable[[dict], None]):
        self._on_update = callback

    def get_ships(self) -> list:
        """Aktuelle Schiffe (nur mit Position)."""
        self._remove_stale()
        return [s for s in self.ships.values() if s.get("lat") is not None and s.get("lon") is not None]

    def get_ships_dict(self) -> dict:
        self._remove_stale()
        return dict(self.ships)

    def is_connected(self) -> bool:
        return self._connected

    def get_source(self) -> Optional[str]:
        return self._source

    def _remove_stale(self):
        cutoff = datetime.utcnow() - timedelta(minutes=AIS_STALE_MINUTES)
        stale = []
        for mmsi, s in self.ships.items():
            try:
                ts = datetime.fromisoformat(s.get("timestamp", ""))
                if ts < cutoff:
                    stale.append(mmsi)
            except Exception:
                stale.append(mmsi)
        for mmsi in stale:
            del self.ships[mmsi]

    def _process_line(self, line: str):
        line = (line or "").strip()
        if not line:
            return

        # AIS-catcher JSON (json_full)
        if line.startswith("{"):
            try:
                data = json.loads(line)
                mmsi = data.get("mmsi") or data.get("MMSI")
                if not mmsi:
                    return
                mmsi = str(mmsi)
                lat = data.get("lat") or data.get("latitude")
                lon = data.get("lon") or data.get("longitude")
                if lat is None or lon is None:
                    # Nur Static (Typ 5) – mergen
                    existing = self.ships.get(mmsi, {})
                    update = {
                        "mmsi": mmsi,
                        "name": (data.get("name") or data.get("shipname") or "").strip() or existing.get("name"),
                        "callsign": (data.get("callsign") or "").strip() or existing.get("callsign"),
                        "destination": (data.get("destination") or "").strip() or existing.get("destination"),
                        "timestamp": datetime.utcnow().isoformat(),
                        "type": "ship",
                    }
                    st = data.get("shiptype") or data.get("ship_type")
                    if st is not None:
                        ti = get_ship_type_info(int(st))
                        update["ship_type"] = int(st)
                        update["ship_type_name"] = ti["name"]
                        update["ship_category"] = ti["category"]
                        update["ship_color"] = ti["color"]
                    self.ships[mmsi] = _merge_ship(existing, update)
                    if self._on_update:
                        self._on_update(self.ships[mmsi])
                    return
                existing = self.ships.get(mmsi, {})
                sog = data.get("sog") or data.get("speed")
                cog = data.get("cog") or data.get("course")
                update = {
                    "mmsi": mmsi,
                    "lat": round(float(lat), 6),
                    "lon": round(float(lon), 6),
                    "speed": round(float(sog), 1) if sog is not None else existing.get("speed"),
                    "course": round(float(cog), 1) if cog is not None else existing.get("course"),
                    "heading": data.get("heading") or existing.get("heading"),
                    "name": (data.get("name") or data.get("shipname") or "").strip() or existing.get("name"),
                    "callsign": (data.get("callsign") or "").strip() or existing.get("callsign"),
                    "destination": (data.get("destination") or "").strip() or existing.get("destination"),
                    "timestamp": datetime.utcnow().isoformat(),
                    "type": "ship",
                }
                st = data.get("shiptype") or data.get("ship_type")
                if st is not None:
                    ti = get_ship_type_info(int(st))
                    update["ship_type"] = int(st)
                    update["ship_type_name"] = ti["name"]
                    update["ship_category"] = ti["category"]
                    update["ship_color"] = ti["color"]
                else:
                    update["ship_type_name"] = existing.get("ship_type_name", "Unbekannt")
                    update["ship_category"] = existing.get("ship_category", "other")
                    update["ship_color"] = existing.get("ship_color", "#64748b")
                ns = data.get("nav_status") or data.get("status")
                if ns is not None:
                    nsi = get_nav_status_info(int(ns))
                    update["status"] = int(ns)
                    update["status_name"] = nsi["short"]
                    update["status_icon"] = nsi["icon"]
                else:
                    update["status_name"] = existing.get("status_name", "Motorfahrt")
                    update["status_icon"] = existing.get("status_icon", "🚢")
                self.ships[mmsi] = _merge_ship(existing, update)
                if self._on_update:
                    self._on_update(self.ships[mmsi])
            except (json.JSONDecodeError, TypeError, ValueError) as e:
                pass
            return

        # NMEA (!AIVDM / !AIVDO)
        if not line.startswith("!AIVDM") and not line.startswith("!AIVDO"):
            return
        if not PYAIS_AVAILABLE:
            return
        try:
            msg = decode(line)
            ship = _ship_from_ais_message(msg)
            if not ship:
                return
            mmsi = ship["mmsi"]
            existing = self.ships.get(mmsi, {})
            self.ships[mmsi] = _merge_ship(existing, ship)
            if self._on_update:
                self._on_update(self.ships[mmsi])
        except Exception:
            pass

    async def _read_tcp(self):
        """Verbindet zu AIS-catcher TCP und liest Zeilen."""
        while self._running:
            try:
                reader, writer = await asyncio.open_connection(AIS_TCP_HOST, AIS_TCP_PORT)
                self._connected = True
                self._source = "tcp"
                print(f"[AIS] Verbunden mit AIS-catcher TCP {AIS_TCP_HOST}:{AIS_TCP_PORT}")
                try:
                    while self._running:
                        line = await asyncio.wait_for(reader.readline(), timeout=60.0)
                        if not line:
                            break
                        self._process_line(line.decode("utf-8", errors="ignore"))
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
                if self._running:
                    await asyncio.sleep(5)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._connected = False
                self._source = None
                print(f"[AIS] TCP Fehler: {e}")
                await asyncio.sleep(5)
        self._connected = False
        self._source = None

    async def start(self):
        """Startet AIS-Empfang: Verbindung zu AIS-catcher TCP (Port 5010)."""
        if self._running:
            return
        self._running = True
        self._reader_task = asyncio.create_task(self._read_tcp())
        print("[AIS] AIS-Empfänger gestartet – verbinde mit AIS-catcher TCP (nur Live-Daten)")

    async def stop(self):
        self._running = False
        if self._reader_task:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except asyncio.CancelledError:
                pass
        if self._process:
            self._process.terminate()
            self._process = None
        self._connected = False
        self._source = None
        print("[AIS] AIS-Empfänger gestoppt.")
