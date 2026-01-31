"""
Schiffs-Datenbank und AIS-Simulation.
Da keine lokale AIS-Hardware verfügbar ist, simulieren wir realistische Schiffsdaten
basierend auf echten Schiffsrouten.
"""
import math
import random
from datetime import datetime

# AIS Schiffstypen (MMSI Typ-Codes)
SHIP_TYPES = {
    20: {"name": "Wing in Ground", "category": "special", "color": "#9333ea"},
    30: {"name": "Fischerboot", "category": "fishing", "color": "#06b6d4"},
    31: {"name": "Schlepper", "category": "tug", "color": "#f59e0b"},
    32: {"name": "Schlepper", "category": "tug", "color": "#f59e0b"},
    33: {"name": "Baggerschiff", "category": "dredger", "color": "#78716c"},
    34: {"name": "Taucharbeiten", "category": "diving", "color": "#0ea5e9"},
    35: {"name": "Militärschiff", "category": "military", "color": "#1e3a5f"},
    36: {"name": "Segelboot", "category": "sailing", "color": "#10b981"},
    37: {"name": "Yacht", "category": "pleasure", "color": "#8b5cf6"},
    40: {"name": "Hochgeschwindigkeit", "category": "hsc", "color": "#ef4444"},
    50: {"name": "Lotsenboot", "category": "pilot", "color": "#fbbf24"},
    51: {"name": "SAR Rettung", "category": "sar", "color": "#dc2626"},
    52: {"name": "Schlepper", "category": "tug", "color": "#f59e0b"},
    53: {"name": "Hafenschlepper", "category": "tug", "color": "#f59e0b"},
    54: {"name": "Anti-Pollution", "category": "special", "color": "#22c55e"},
    55: {"name": "Polizei", "category": "law", "color": "#1d4ed8"},
    60: {"name": "Passagierschiff", "category": "passenger", "color": "#3b82f6"},
    61: {"name": "Passagierschiff", "category": "passenger", "color": "#3b82f6"},
    62: {"name": "Passagierschiff", "category": "passenger", "color": "#3b82f6"},
    63: {"name": "Passagierschiff", "category": "passenger", "color": "#3b82f6"},
    64: {"name": "Passagierschiff", "category": "passenger", "color": "#3b82f6"},
    69: {"name": "Passagierfähre", "category": "passenger", "color": "#3b82f6"},
    70: {"name": "Frachtschiff", "category": "cargo", "color": "#f97316"},
    71: {"name": "Frachtschiff", "category": "cargo", "color": "#f97316"},
    72: {"name": "Frachtschiff", "category": "cargo", "color": "#f97316"},
    73: {"name": "Frachtschiff", "category": "cargo", "color": "#f97316"},
    74: {"name": "Containerschiff", "category": "cargo", "color": "#f97316"},
    79: {"name": "Frachtschiff", "category": "cargo", "color": "#f97316"},
    80: {"name": "Tanker", "category": "tanker", "color": "#ef4444"},
    81: {"name": "Tanker", "category": "tanker", "color": "#ef4444"},
    82: {"name": "Tanker", "category": "tanker", "color": "#ef4444"},
    83: {"name": "Tanker", "category": "tanker", "color": "#ef4444"},
    84: {"name": "LNG Tanker", "category": "tanker", "color": "#dc2626"},
    89: {"name": "Tanker", "category": "tanker", "color": "#ef4444"},
    90: {"name": "Sonstiges", "category": "other", "color": "#64748b"},
}

# Navigationsstatus
NAV_STATUS = {
    0: {"name": "Under way using engine", "short": "Motorfahrt", "icon": "🚢"},
    1: {"name": "At anchor", "short": "Vor Anker", "icon": "⚓"},
    2: {"name": "Not under command", "short": "Manövrierunfähig", "icon": "⚠️"},
    3: {"name": "Restricted manoeuvrability", "short": "Eingeschränkt", "icon": "🔶"},
    4: {"name": "Constrained by draught", "short": "Tiefgangbeschränkt", "icon": "📏"},
    5: {"name": "Moored", "short": "Festgemacht", "icon": "🔗"},
    6: {"name": "Aground", "short": "Auf Grund", "icon": "🚨"},
    7: {"name": "Engaged in fishing", "short": "Fischend", "icon": "🎣"},
    8: {"name": "Under way sailing", "short": "Segelnd", "icon": "⛵"},
}

# Große Häfen für Simulation
PORTS = {
    "DEHAM": {"name": "Hamburg", "country": "DE", "lat": 53.5461, "lon": 9.9663, "type": "major"},
    "DEBRV": {"name": "Bremerhaven", "country": "DE", "lat": 53.5396, "lon": 8.5809, "type": "major"},
    "NLRTM": {"name": "Rotterdam", "country": "NL", "lat": 51.9054, "lon": 4.4661, "type": "major"},
    "BEANR": {"name": "Antwerpen", "country": "BE", "lat": 51.2607, "lon": 4.4024, "type": "major"},
    "DEWVN": {"name": "Wilhelmshaven", "country": "DE", "lat": 53.5186, "lon": 8.1439, "type": "oil"},
    "DEROS": {"name": "Rostock", "country": "DE", "lat": 54.0924, "lon": 12.0991, "type": "ferry"},
    "DEKEL": {"name": "Kiel", "country": "DE", "lat": 54.3233, "lon": 10.1228, "type": "ferry"},
    "DELBC": {"name": "Lübeck", "country": "DE", "lat": 53.8873, "lon": 10.7627, "type": "cargo"},
    "DKCPH": {"name": "Kopenhagen", "country": "DK", "lat": 55.6867, "lon": 12.5994, "type": "cruise"},
    "SEGOT": {"name": "Göteborg", "country": "SE", "lat": 57.6880, "lon": 11.9144, "type": "major"},
    "NOOSL": {"name": "Oslo", "country": "NO", "lat": 59.9043, "lon": 10.7598, "type": "cruise"},
    "GBFXT": {"name": "Felixstowe", "country": "GB", "lat": 51.9545, "lon": 1.3275, "type": "container"},
}

# Echte Schiffsnamen (inspiriert von echten Schiffen)
SHIP_NAMES = {
    "cargo": [
        "EVER GIVEN", "MSC OSCAR", "MAERSK MADRID", "COSCO SHIPPING ALPS",
        "CMA CGM MARCO POLO", "HAMBURG EXPRESS", "BREMEN SENATOR", "NORDIC HAMBURG",
        "ATLANTIC STAR", "BALTIC MERCHANT", "NORTH SEA TRADER", "ELBE CARRIER",
    ],
    "tanker": [
        "CRUDE VOYAGER", "NORD STREAM", "BALTIC TIDE", "CHEMICAL PIONEER",
        "NORDIC OIL", "SEAWAY ENDEAVOUR", "MAERSK TANKER", "NORTH SEA OIL",
    ],
    "passenger": [
        "AIDA NOVA", "MEIN SCHIFF 6", "COSTA SMERALDA", "MSC VIRTUOSA",
        "SPIRIT OF ADVENTURE", "STENA GERMANICA", "COLOR FANTASY", "DFDS PEARL",
    ],
    "fishing": [
        "NORDSEE", "BALTIC FISHER", "KUTTER CUXHAVEN", "KRABBE I",
        "SEELACHS", "HERING QUEEN", "GARNELE", "FISCHKUTTER HELGOLAND",
    ],
    "tug": [
        "BUGSIER 10", "FAIRPLAY 33", "TITAN", "SMIT HUDSON",
        "VB ELBE", "BUGSIER HAMBURG", "EUROPA TUG", "NORTH SEA ASSIST",
    ],
}


def generate_mmsi(country: str = "DE", index: int = 0) -> str:
    """Generiert eine realistische MMSI-Nummer."""
    mids = {"DE": "211", "NL": "244", "BE": "205", "DK": "219", "NO": "257", "SE": "265", "GB": "235"}
    mid = mids.get(country, "211")
    return f"{mid}{100000 + index * 11111:06d}"[:9]


def get_ship_type_info(type_code: int) -> dict:
    """Gibt Schiffstyp-Info zurück."""
    return SHIP_TYPES.get(type_code, SHIP_TYPES[90])


def get_nav_status_info(status: int) -> dict:
    """Gibt Navigationsstatus-Info zurück."""
    return NAV_STATUS.get(status, NAV_STATUS[0])


class ShipSimulator:
    """Simuliert realistische Schiffsbewegungen."""
    
    def __init__(self):
        self.ships = {}
        self.time = 0
        self._init_ships()
    
    def _init_ships(self):
        """Initialisiert Schiffe auf verschiedenen Routen."""
        ship_configs = [
            # Container/Fracht auf Hauptrouten
            {"type": 74, "route": ["NLRTM", "DEHAM"], "speed": 14, "name_cat": "cargo"},
            {"type": 74, "route": ["BEANR", "DEBRV"], "speed": 15, "name_cat": "cargo"},
            {"type": 70, "route": ["DEHAM", "SEGOT"], "speed": 12, "name_cat": "cargo"},
            {"type": 74, "route": ["GBFXT", "NLRTM"], "speed": 16, "name_cat": "cargo"},
            {"type": 70, "route": ["DELBC", "NOOSL"], "speed": 11, "name_cat": "cargo"},
            # Tanker
            {"type": 80, "route": ["DEWVN", "NLRTM"], "speed": 10, "name_cat": "tanker"},
            {"type": 84, "route": ["NOOSL", "DEHAM"], "speed": 12, "name_cat": "tanker"},
            {"type": 80, "route": ["NLRTM", "DEWVN"], "speed": 11, "name_cat": "tanker"},
            # Fähren/Passagiere
            {"type": 69, "route": ["DEROS", "SEGOT"], "speed": 18, "name_cat": "passenger"},
            {"type": 60, "route": ["DEKEL", "NOOSL"], "speed": 20, "name_cat": "passenger"},
            {"type": 69, "route": ["DKCPH", "NOOSL"], "speed": 22, "name_cat": "passenger"},
            # Kreuzfahrt
            {"type": 60, "route": ["DEHAM", "NOOSL"], "speed": 16, "name_cat": "passenger"},
            # Fischerei
            {"type": 30, "route": ["DEHAM", "DEBRV"], "speed": 6, "name_cat": "fishing"},
            {"type": 30, "route": ["DEKEL", "DEROS"], "speed": 5, "name_cat": "fishing"},
            # Schlepper
            {"type": 52, "route": ["DEHAM", "DEHAM"], "speed": 4, "name_cat": "tug", "local": True},
            {"type": 52, "route": ["NLRTM", "NLRTM"], "speed": 3, "name_cat": "tug", "local": True},
        ]
        
        for i, config in enumerate(ship_configs):
            country = PORTS[config["route"][0]]["country"]
            mmsi = generate_mmsi(country, i)
            
            names = SHIP_NAMES.get(config["name_cat"], SHIP_NAMES["cargo"])
            name = names[i % len(names)]
            
            # Startposition zwischen den Häfen
            port1 = PORTS[config["route"][0]]
            port2 = PORTS[config["route"][1]]
            progress = random.random()
            
            if config.get("local"):
                # Lokale Schiffe (Schlepper) in Hafennähe
                lat = port1["lat"] + random.uniform(-0.05, 0.05)
                lon = port1["lon"] + random.uniform(-0.05, 0.05)
            else:
                lat = port1["lat"] + (port2["lat"] - port1["lat"]) * progress
                lon = port1["lon"] + (port2["lon"] - port1["lon"]) * progress
            
            # Kurs berechnen
            course = math.degrees(math.atan2(
                port2["lon"] - port1["lon"],
                port2["lat"] - port1["lat"]
            )) % 360
            
            self.ships[mmsi] = {
                "mmsi": mmsi,
                "name": name,
                "callsign": f"D{mmsi[3:7]}",
                "ship_type": config["type"],
                "lat": lat,
                "lon": lon,
                "speed": config["speed"] + random.uniform(-2, 2),
                "course": course,
                "heading": course + random.uniform(-5, 5),
                "destination": PORTS[config["route"][1]]["name"],
                "origin": PORTS[config["route"][0]]["name"],
                "status": 0,
                "route": config["route"],
                "progress": progress,
                "local": config.get("local", False),
            }
    
    def update(self):
        """Aktualisiert Schiffspositionen."""
        self.time += 1
        
        for mmsi, ship in self.ships.items():
            port1 = PORTS[ship["route"][0]]
            port2 = PORTS[ship["route"][1]]
            
            if ship["local"]:
                # Lokale Schiffe bewegen sich zufällig im Hafen
                ship["lat"] += random.uniform(-0.001, 0.001)
                ship["lon"] += random.uniform(-0.001, 0.001)
                ship["course"] = random.uniform(0, 360)
                # Bleibe in Hafennähe
                max_dist = 0.1
                if abs(ship["lat"] - port1["lat"]) > max_dist:
                    ship["lat"] = port1["lat"] + random.uniform(-max_dist/2, max_dist/2)
                if abs(ship["lon"] - port1["lon"]) > max_dist:
                    ship["lon"] = port1["lon"] + random.uniform(-max_dist/2, max_dist/2)
            else:
                # Fortschritt auf Route
                speed_factor = ship["speed"] / 1000  # Vereinfacht
                ship["progress"] += speed_factor * 0.01
                
                # Am Ziel angekommen -> umkehren
                if ship["progress"] >= 1:
                    ship["progress"] = 0
                    ship["route"] = [ship["route"][1], ship["route"][0]]
                    ship["origin"], ship["destination"] = ship["destination"], ship["origin"]
                
                # Neue Position
                ship["lat"] = port1["lat"] + (port2["lat"] - port1["lat"]) * ship["progress"]
                ship["lon"] = port1["lon"] + (port2["lon"] - port1["lon"]) * ship["progress"]
                
                # Kurs aktualisieren
                ship["course"] = math.degrees(math.atan2(
                    port2["lon"] - port1["lon"],
                    port2["lat"] - port1["lat"]
                )) % 360
            
            # Kleine Variationen
            ship["speed"] = max(0, ship["speed"] + random.uniform(-0.1, 0.1))
            ship["heading"] = (ship["course"] + random.uniform(-3, 3)) % 360
    
    def get_ships(self) -> list:
        """Gibt aktuelle Schiffsdaten zurück."""
        result = []
        now = datetime.utcnow()
        
        for mmsi, ship in self.ships.items():
            type_info = get_ship_type_info(ship["ship_type"])
            status_info = get_nav_status_info(ship["status"])
            
            result.append({
                "mmsi": ship["mmsi"],
                "name": ship["name"],
                "callsign": ship["callsign"],
                "ship_type": ship["ship_type"],
                "ship_type_name": type_info["name"],
                "ship_category": type_info["category"],
                "ship_color": type_info["color"],
                "lat": round(ship["lat"], 6),
                "lon": round(ship["lon"], 6),
                "speed": round(ship["speed"], 1),
                "course": round(ship["course"], 1),
                "heading": round(ship["heading"], 1),
                "destination": ship["destination"],
                "origin": ship.get("origin"),
                "status": ship["status"],
                "status_name": status_info["short"],
                "status_icon": status_info["icon"],
                "timestamp": now.isoformat(),
                "type": "ship",
            })
        
        return result
