"""
RTL-SDR Web App - FastAPI Backend
Hybrid: AIS lokal via RTL-SDR, ADS-B lokal (dump1090) oder API-Fallback (adsb.fi)
"""
import asyncio
import json
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Set, Optional
from contextlib import asynccontextmanager
from collections import defaultdict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

sys.path.insert(0, str(Path(__file__).parent))
from config import WEBSOCKET_UPDATE_INTERVAL, FREQUENCIES, BASE_DIR, AIS_CATCHER_PATH
from aircraft_data import enrich_aircraft_data, AIRLINES, AIRPORTS
from ais_receiver import AISReceiver
from adsb_receiver import ADSBReceiver, DUMP1090_PATH

# WebSocket Verbindungen
websocket_connections: Set[WebSocket] = set()

# Echte Empfänger (keine APIs, keine Simulation)
ais_receiver = AISReceiver()
adsb_receiver = ADSBReceiver()

# Externe Prozesse (werden vom Backend gestartet)
ais_catcher_process: Optional[subprocess.Popen] = None
dump1090_process: Optional[subprocess.Popen] = None

# Daten-Cache
data_cache = {
    "aircraft": {},
    "ships": {},
    "weather": {},
    "stats": {
        "uptime_start": None,
        "messages_received": 0,
    },
    "analytics": {
        "airlines": defaultdict(int),
        "countries": defaultdict(int),
        "altitude_distribution": defaultdict(int),
        "ship_types": defaultdict(int),
    }
}


def sync_aircraft_from_adsb():
    """Übernimmt Flugzeuge aus ADS-B-Empfänger und enriched die Daten."""
    raw_aircraft = adsb_receiver.get_aircraft_dict()
    
    data_cache["analytics"]["airlines"] = defaultdict(int)
    data_cache["analytics"]["countries"] = defaultdict(int)
    data_cache["analytics"]["altitude_distribution"] = defaultdict(int)
    
    enriched_aircraft = {}
    for icao, ac in raw_aircraft.items():
        if ac.get("lat") is None or ac.get("lon") is None:
            continue
        
        enriched = enrich_aircraft_data(ac)
        enriched_aircraft[icao] = enriched
        
        if enriched.get("airline"):
            data_cache["analytics"]["airlines"][enriched["airline"]] += 1
        country = enriched.get("country", "Unknown")
        data_cache["analytics"]["countries"][country] += 1
        altitude = enriched.get("altitude")
        if altitude:
            alt_bucket = (int(altitude) // 10000) * 10000
            data_cache["analytics"]["altitude_distribution"][f"{alt_bucket}-{alt_bucket+10000}"] += 1
    
    data_cache["aircraft"] = enriched_aircraft
    data_cache["stats"]["messages_received"] = adsb_receiver.get_messages_received()


def sync_ships_from_ais():
    """Übernimmt Schiffe aus AIS-Empfänger (nur Live-Daten)."""
    data_cache["ships"] = ais_receiver.get_ships_dict()
    data_cache["analytics"]["ship_types"] = defaultdict(int)
    for ship in data_cache["ships"].values():
        data_cache["analytics"]["ship_types"][ship.get("ship_category", "other")] += 1


async def broadcast_data():
    """Sendet Daten an alle WebSocket-Clients."""
    if not websocket_connections:
        return
    
    message = json.dumps({
        "type": "update",
        "timestamp": datetime.utcnow().isoformat(),
        "aircraft": list(data_cache["aircraft"].values()),
        "ships": list(data_cache["ships"].values()),
        "weather": list(data_cache["weather"].values()),
        "stats": {
            "aircraft_count": len(data_cache["aircraft"]),
            "ship_count": len(data_cache["ships"]),
            "messages_received": data_cache["stats"]["messages_received"],
            "adsb_connected": adsb_receiver.is_connected(),
            "adsb_source": adsb_receiver.get_source(),
            "ais_connected": ais_receiver.is_connected(),
            "ais_source": ais_receiver.get_source(),
        }
    })
    
    disconnected = set()
    for ws in websocket_connections:
        try:
            await ws.send_text(message)
        except Exception:
            disconnected.add(ws)
    
    websocket_connections.difference_update(disconnected)


async def periodic_update():
    """Periodisches Update – nur Live-Daten von RTL-SDR."""
    while True:
        sync_aircraft_from_adsb()
        sync_ships_from_ais()
        await broadcast_data()
        await asyncio.sleep(WEBSOCKET_UPDATE_INTERVAL)


def list_rtlsdr_devices():
    """Listet verfügbare RTL-SDR Geräte."""
    devices = []
    try:
        # Versuche rtl_test oder AIS-catcher -l
        if AIS_CATCHER_PATH.exists():
            result = subprocess.run(
                [str(AIS_CATCHER_PATH), "-l"],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=str(AIS_CATCHER_PATH.parent),
            )
            output = result.stdout + result.stderr
            # Parse "Found X device(s):"
            for line in output.split("\n"):
                if "Found" in line and "device" in line:
                    try:
                        count = int(line.split()[1])
                        return count
                    except:
                        pass
                if "RTL" in line or "Blog" in line:
                    devices.append(line.strip())
    except Exception as e:
        print(f"[DEBUG] Geräte-Check Fehler: {e}", flush=True)
    return len(devices) if devices else 0


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle-Management."""
    print("=" * 60, flush=True)
    print("  RTL-SDR Live Tracker - Hybrid Mode", flush=True)
    print("  AIS: lokal via RTL-SDR | ADS-B: lokal oder API-Fallback", flush=True)
    print("=" * 60, flush=True)
    
    data_cache["stats"]["uptime_start"] = datetime.utcnow().isoformat()
    
    # Prüfe verfügbare RTL-SDR Geräte
    device_count = list_rtlsdr_devices()
    print(f"[INFO] Gefundene RTL-SDR Geraete: {device_count}", flush=True)
    
    if device_count == 0:
        print("[WARN] Kein RTL-SDR gefunden! Bitte anschliessen.", flush=True)
    elif device_count == 1:
        print("[INFO] Ein RTL-SDR gefunden - kann nur EINE Frequenz empfangen", flush=True)
        print("[INFO] Waehle: ADS-B (1090 MHz) ODER AIS (162 MHz)", flush=True)
    else:
        print(f"[INFO] {device_count} RTL-SDR gefunden - ADS-B und AIS parallel moeglich!", flush=True)
    
    global dump1090_process, ais_catcher_process
    
    # ADS-B Strategie: Bei nur 1 SDR direkt API verwenden (SDR wird für AIS gebraucht)
    use_adsb_api = (device_count <= 1)
    
    if use_adsb_api:
        print("[INFO] Nur 1 RTL-SDR - AIS lokal, ADS-B via adsb.fi API", flush=True)
    else:
        # Bei 2+ SDRs: dump1090 für ADS-B starten (Device 0)
        if DUMP1090_PATH.exists():
            try:
                dump1090_process = subprocess.Popen(
                    [str(DUMP1090_PATH), "--net", "--quiet", "--device-index", "0"],
                    cwd=str(DUMP1090_PATH.parent),
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                )
                print(f"[OK] dump1090 gestartet (PID: {dump1090_process.pid}) - ADS-B auf Device 0", flush=True)
                await asyncio.sleep(3)
                
                # Prüfe ob Prozess noch läuft
                if dump1090_process.poll() is not None:
                    print(f"[WARN] dump1090 beendet - wechsle zu API", flush=True)
                    use_adsb_api = True
            except Exception as e:
                print(f"[WARN] dump1090 Start fehlgeschlagen: {e} - wechsle zu API", flush=True)
                use_adsb_api = True
        else:
            print("[INFO] dump1090 nicht gefunden - verwende adsb.fi API", flush=True)
            use_adsb_api = True
    
    # AIS-catcher starten (Device 1 wenn vorhanden, sonst Device 0)
    if AIS_CATCHER_PATH.exists():
        device_idx = "1" if device_count >= 2 else "0"
        try:
            ais_catcher_process = subprocess.Popen(
                [str(AIS_CATCHER_PATH), "-d", device_idx, "-S", "5010", "-o", "5", "-q"],
                cwd=str(AIS_CATCHER_PATH.parent),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            print(f"[OK] AIS-catcher gestartet (PID: {ais_catcher_process.pid}) - AIS auf Device {device_idx}", flush=True)
            await asyncio.sleep(3)
        except Exception as e:
            print(f"[WARN] AIS-catcher Start fehlgeschlagen: {e}", flush=True)
    else:
        print("[INFO] AIS-catcher nicht gefunden", flush=True)
    
    # ADS-B Empfänger starten (API oder dump1090)
    if use_adsb_api:
        print("[INFO] Starte ADS-B Empfaenger (adsb.fi API)...", flush=True)
    else:
        print("[INFO] Verbinde mit dump1090 (Port 30003)...", flush=True)
    await adsb_receiver.start(use_api=use_adsb_api)
    
    # AIS Empfänger starten (verbindet mit AIS-catcher)
    print("[INFO] Verbinde mit AIS-catcher (Port 5010)...", flush=True)
    await ais_receiver.start()
    
    # Kurz warten auf erste Daten
    await asyncio.sleep(3)
    sync_aircraft_from_adsb()
    sync_ships_from_ais()
    
    update_task = asyncio.create_task(periodic_update())
    
    print("=" * 60, flush=True)
    adsb_status = "verbunden" if adsb_receiver.is_connected() else "warte auf dump1090"
    ais_status = "verbunden" if ais_receiver.is_connected() else "warte auf AIS-catcher"
    print(f"  [OK] Flugzeuge: {len(data_cache['aircraft'])} (ADS-B: {adsb_status})", flush=True)
    print(f"  [OK] Schiffe: {len(data_cache['ships'])} (AIS: {ais_status})", flush=True)
    print("", flush=True)
    print("  Backend: http://localhost:8000", flush=True)
    print("  Frontend: http://localhost:3000", flush=True)
    print("=" * 60, flush=True)
    
    if not adsb_receiver.is_connected() and not ais_receiver.is_connected():
        print("", flush=True)
        print("[HINWEIS] Keine Verbindung zu Decodern!", flush=True)
        print("  - Fuer ADS-B: dump1090.exe in adsb/ installieren", flush=True)
        print("  - Fuer AIS: AIS-catcher.exe in ais/ installieren", flush=True)
        print("", flush=True)
    
    yield
    
    print("Beende...", flush=True)
    update_task.cancel()
    await adsb_receiver.stop()
    await ais_receiver.stop()
    
    if dump1090_process and dump1090_process.poll() is None:
        dump1090_process.terminate()
        dump1090_process = None
        print("[OK] dump1090 beendet", flush=True)
    
    if ais_catcher_process and ais_catcher_process.poll() is None:
        ais_catcher_process.terminate()
        ais_catcher_process = None
        print("[OK] AIS-catcher beendet", flush=True)


# FastAPI App
app = FastAPI(
    title="RTL-SDR Live Tracker",
    version="4.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "name": "RTL-SDR Live Tracker",
        "version": "4.1.0",
        "mode": "HYBRID",
        "aircraft": len(data_cache["aircraft"]),
        "ships": len(data_cache["ships"]),
        "adsb_connected": adsb_receiver.is_connected(),
        "adsb_source": adsb_receiver.get_source(),
        "ais_connected": ais_receiver.is_connected(),
        "ais_source": ais_receiver.get_source(),
        "features": ["adsb_hybrid", "ais_local", "api_fallback"],
    }


@app.get("/api/aircraft")
async def get_aircraft():
    source_name = "Nicht verbunden"
    if adsb_receiver.is_connected():
        source_name = "adsb.fi API" if adsb_receiver.get_source() == "api" else "RTL-SDR (dump1090)"
    return {
        "count": len(data_cache["aircraft"]),
        "source": source_name,
        "adsb_connected": adsb_receiver.is_connected(),
        "adsb_source": adsb_receiver.get_source(),
        "aircraft": list(data_cache["aircraft"].values()),
    }


@app.get("/api/aircraft/{icao}")
async def get_aircraft_detail(icao: str):
    aircraft = data_cache["aircraft"].get(icao.upper())
    if not aircraft:
        return {"error": "Aircraft not found"}
    return aircraft


@app.get("/api/ships")
async def get_ships():
    return {
        "count": len(data_cache["ships"]),
        "source": "RTL-SDR (AIS-catcher)" if ais_receiver.is_connected() else "Nicht verbunden",
        "ais_connected": ais_receiver.is_connected(),
        "ais_source": ais_receiver.get_source(),
        "ships": list(data_cache["ships"].values()),
    }


@app.get("/api/ships/{mmsi}")
async def get_ship_detail(mmsi: str):
    ship = data_cache["ships"].get(mmsi)
    if not ship:
        return {"error": "Ship not found"}
    return ship


@app.get("/api/airports")
async def get_airports():
    return {
        "count": len(AIRPORTS),
        "airports": [{"icao": k, **v} for k, v in AIRPORTS.items()],
    }


@app.get("/api/airlines")
async def get_airlines():
    return {
        "count": len(AIRLINES),
        "airlines": [{"code": code, **data} for code, data in AIRLINES.items()],
    }


@app.get("/api/analytics")
async def get_analytics():
    return {
        "aircraft": {
            "total": len(data_cache["aircraft"]),
            "on_ground": sum(1 for a in data_cache["aircraft"].values() if a.get("on_ground")),
            "in_air": sum(1 for a in data_cache["aircraft"].values() if not a.get("on_ground")),
            "airlines": dict(sorted(data_cache["analytics"]["airlines"].items(), key=lambda x: -x[1])[:15]),
            "countries": dict(sorted(data_cache["analytics"]["countries"].items(), key=lambda x: -x[1])[:15]),
            "altitude_distribution": dict(data_cache["analytics"]["altitude_distribution"]),
        },
        "ships": {
            "total": len(data_cache["ships"]),
            "types": dict(data_cache["analytics"]["ship_types"]),
            "ais_connected": ais_receiver.is_connected(),
            "ais_source": ais_receiver.get_source(),
        },
        "system": {
            "uptime_seconds": int((datetime.utcnow() - datetime.fromisoformat(data_cache["stats"]["uptime_start"])).total_seconds()) if data_cache["stats"]["uptime_start"] else 0,
            "messages_received": data_cache["stats"]["messages_received"],
            "websocket_clients": len(websocket_connections),
        }
    }


@app.get("/api/stats")
async def get_stats():
    uptime = 0
    if data_cache["stats"]["uptime_start"]:
        try:
            start = datetime.fromisoformat(data_cache["stats"]["uptime_start"])
            uptime = int((datetime.utcnow() - start).total_seconds())
        except:
            pass
    
    adsb_source_name = "Nicht verbunden"
    if adsb_receiver.is_connected():
        adsb_source_name = "adsb.fi API" if adsb_receiver.get_source() == "api" else "RTL-SDR (dump1090)"
    
    return {
        "mode": "HYBRID",
        "aircraft_count": len(data_cache["aircraft"]),
        "aircraft_source": adsb_source_name,
        "ship_count": len(data_cache["ships"]),
        "ship_source": "RTL-SDR (AIS-catcher)" if ais_receiver.is_connected() else "Nicht verbunden",
        "adsb_connected": adsb_receiver.is_connected(),
        "adsb_source": adsb_receiver.get_source(),
        "ais_connected": ais_receiver.is_connected(),
        "ais_source": ais_receiver.get_source(),
        "messages_received": data_cache["stats"]["messages_received"],
        "uptime_seconds": uptime,
        "websocket_clients": len(websocket_connections),
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    websocket_connections.add(websocket)
    print(f"[WS] +1 Client ({len(websocket_connections)} aktiv)")
    
    try:
        initial = {
            "type": "init",
            "timestamp": datetime.utcnow().isoformat(),
            "aircraft": list(data_cache["aircraft"].values()),
            "ships": list(data_cache["ships"].values()),
            "weather": [],
            "airports": [{"icao": k, **v} for k, v in AIRPORTS.items()],
            "adsb_connected": adsb_receiver.is_connected(),
            "adsb_source": adsb_receiver.get_source(),
            "ais_connected": ais_receiver.is_connected(),
            "ais_source": ais_receiver.get_source(),
        }
        await websocket.send_text(json.dumps(initial))
        
        while True:
            try:
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                data = json.loads(msg)
                if data.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
            except asyncio.TimeoutError:
                await websocket.send_text(json.dumps({"type": "ping"}))
            except json.JSONDecodeError:
                pass
                
    except WebSocketDisconnect:
        pass
    finally:
        websocket_connections.discard(websocket)
        print(f"[WS] -1 Client ({len(websocket_connections)} aktiv)")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False, log_level="info")
