"""
Flugzeug-Datenbank mit Zusatzinformationen.
ICAO-Präfixe, Airlines, Flugzeugtypen.
"""

# ICAO Präfix -> Land
ICAO_COUNTRIES = {
    "3C": "Deutschland", "3D": "Deutschland",
    "40": "Großbritannien", "43": "Großbritannien",
    "44": "Österreich",
    "46": "Niederlande", "48": "Niederlande",
    "49": "Portugal",
    "4A": "Skandinavien",
    "4B": "Schweiz",
    "4CA": "Irland",
    "50": "Frankreich", "39": "Frankreich",
    "34": "Spanien",
    "A": "USA", "A0": "USA", "A1": "USA", "A2": "USA",
    "A6": "VAE",
    "A7": "Katar",
    "C": "Kanada",
    "78": "China",
    "JA": "Japan",
}

# Callsign Präfix -> Airline Info
AIRLINES = {
    "DLH": {"name": "Lufthansa", "country": "DE", "color": "#0a1c3f", "logo": "✈️"},
    "EWG": {"name": "Eurowings", "country": "DE", "color": "#a6005a", "logo": "✈️"},
    "GWI": {"name": "Germanwings", "country": "DE", "color": "#a6005a", "logo": "✈️"},
    "CFG": {"name": "Condor", "country": "DE", "color": "#ffcc00", "logo": "✈️"},
    "TUI": {"name": "TUIfly", "country": "DE", "color": "#d40e14", "logo": "✈️"},
    "RYR": {"name": "Ryanair", "country": "IE", "color": "#073590", "logo": "🛫"},
    "EZY": {"name": "easyJet", "country": "GB", "color": "#ff6600", "logo": "🛫"},
    "EZS": {"name": "easyJet Switzerland", "country": "CH", "color": "#ff6600", "logo": "🛫"},
    "WZZ": {"name": "Wizz Air", "country": "HU", "color": "#c6007e", "logo": "🛫"},
    "VLG": {"name": "Vueling", "country": "ES", "color": "#ffcc00", "logo": "🛫"},
    "BAW": {"name": "British Airways", "country": "GB", "color": "#2e5c99", "logo": "🇬🇧"},
    "SHT": {"name": "BA Shuttle", "country": "GB", "color": "#2e5c99", "logo": "🇬🇧"},
    "AFR": {"name": "Air France", "country": "FR", "color": "#002157", "logo": "🇫🇷"},
    "KLM": {"name": "KLM", "country": "NL", "color": "#00a1e4", "logo": "🇳🇱"},
    "SWR": {"name": "Swiss", "country": "CH", "color": "#c8102e", "logo": "🇨🇭"},
    "AUA": {"name": "Austrian", "country": "AT", "color": "#c8102e", "logo": "🇦🇹"},
    "BEL": {"name": "Brussels Airlines", "country": "BE", "color": "#003366", "logo": "🇧🇪"},
    "SAS": {"name": "SAS", "country": "SE", "color": "#000066", "logo": "🇸🇪"},
    "FIN": {"name": "Finnair", "country": "FI", "color": "#003580", "logo": "🇫🇮"},
    "NAX": {"name": "Norwegian", "country": "NO", "color": "#d81939", "logo": "🇳🇴"},
    "IBE": {"name": "Iberia", "country": "ES", "color": "#d4213d", "logo": "🇪🇸"},
    "TAP": {"name": "TAP Portugal", "country": "PT", "color": "#00524b", "logo": "🇵🇹"},
    "AZA": {"name": "Alitalia/ITA", "country": "IT", "color": "#0a5943", "logo": "🇮🇹"},
    "THY": {"name": "Turkish Airlines", "country": "TR", "color": "#c8102e", "logo": "🇹🇷"},
    "UAE": {"name": "Emirates", "country": "AE", "color": "#c8102e", "logo": "🇦🇪"},
    "ETD": {"name": "Etihad", "country": "AE", "color": "#bd8b13", "logo": "🇦🇪"},
    "QTR": {"name": "Qatar Airways", "country": "QA", "color": "#5c0931", "logo": "🇶🇦"},
    "SIA": {"name": "Singapore Airlines", "country": "SG", "color": "#f7941e", "logo": "🇸🇬"},
    "CPA": {"name": "Cathay Pacific", "country": "HK", "color": "#006564", "logo": "🇭🇰"},
    "UAL": {"name": "United Airlines", "country": "US", "color": "#002244", "logo": "🇺🇸"},
    "AAL": {"name": "American Airlines", "country": "US", "color": "#0078d2", "logo": "🇺🇸"},
    "DAL": {"name": "Delta Air Lines", "country": "US", "color": "#003366", "logo": "🇺🇸"},
    "SWA": {"name": "Southwest", "country": "US", "color": "#304cb2", "logo": "🇺🇸"},
    "ACA": {"name": "Air Canada", "country": "CA", "color": "#f01428", "logo": "🇨🇦"},
    "CSN": {"name": "China Southern", "country": "CN", "color": "#008bcb", "logo": "🇨🇳"},
    "CES": {"name": "China Eastern", "country": "CN", "color": "#1d3a7c", "logo": "🇨🇳"},
    "CCA": {"name": "Air China", "country": "CN", "color": "#c8102e", "logo": "🇨🇳"},
    "JAL": {"name": "Japan Airlines", "country": "JP", "color": "#c8102e", "logo": "🇯🇵"},
    "ANA": {"name": "All Nippon Airways", "country": "JP", "color": "#003c71", "logo": "🇯🇵"},
    "KAL": {"name": "Korean Air", "country": "KR", "color": "#004990", "logo": "🇰🇷"},
    "LOT": {"name": "LOT Polish", "country": "PL", "color": "#0033a0", "logo": "🇵🇱"},
    "CSA": {"name": "Czech Airlines", "country": "CZ", "color": "#d7182a", "logo": "🇨🇿"},
    "TAR": {"name": "Tunisair", "country": "TN", "color": "#c8102e", "logo": "🇹🇳"},
    "RAM": {"name": "Royal Air Maroc", "country": "MA", "color": "#006233", "logo": "🇲🇦"},
    "MSR": {"name": "EgyptAir", "country": "EG", "color": "#0c2340", "logo": "🇪🇬"},
    "ELY": {"name": "El Al", "country": "IL", "color": "#003399", "logo": "🇮🇱"},
    "SVA": {"name": "Saudia", "country": "SA", "color": "#006633", "logo": "🇸🇦"},
    "PGT": {"name": "Pegasus", "country": "TR", "color": "#fee100", "logo": "🇹🇷"},
    "AEE": {"name": "Aegean", "country": "GR", "color": "#003366", "logo": "🇬🇷"},
    "ROT": {"name": "TAROM", "country": "RO", "color": "#002f6c", "logo": "🇷🇴"},
    "BLA": {"name": "Blue Air", "country": "RO", "color": "#0a2e6c", "logo": "🇷🇴"},
    "VOE": {"name": "Volotea", "country": "ES", "color": "#7c2d91", "logo": "🛫"},
    "TVF": {"name": "Transavia France", "country": "FR", "color": "#00a651", "logo": "🛫"},
    "TRA": {"name": "Transavia", "country": "NL", "color": "#00a651", "logo": "🛫"},
    # Cargo
    "FDX": {"name": "FedEx", "country": "US", "color": "#4d148c", "logo": "📦"},
    "UPS": {"name": "UPS", "country": "US", "color": "#351c15", "logo": "📦"},
    "GTI": {"name": "Atlas Air", "country": "US", "color": "#003366", "logo": "📦"},
    "CLX": {"name": "Cargolux", "country": "LU", "color": "#c8102e", "logo": "📦"},
    "GEC": {"name": "Lufthansa Cargo", "country": "DE", "color": "#0a1c3f", "logo": "📦"},
    "BOX": {"name": "Aerologic", "country": "DE", "color": "#003366", "logo": "📦"},
    # Militär/Regierung
    "GAF": {"name": "German Air Force", "country": "DE", "color": "#2f4f4f", "logo": "🎖️"},
    "RRR": {"name": "Royal Air Force", "country": "GB", "color": "#2f4f4f", "logo": "🎖️"},
    "RFR": {"name": "French Air Force", "country": "FR", "color": "#2f4f4f", "logo": "🎖️"},
    "AME": {"name": "US Air Force", "country": "US", "color": "#2f4f4f", "logo": "🎖️"},
    "RCH": {"name": "US Air Force", "country": "US", "color": "#2f4f4f", "logo": "🎖️"},
}

# Flugzeugtyp aus Callsign-Muster (vereinfacht)
def get_airline_info(callsign: str) -> dict:
    """Extrahiert Airline-Info aus Callsign."""
    if not callsign:
        return None
    
    callsign = callsign.upper().strip()
    
    # Erste 3 Buchstaben sind meist der Airline-Code
    for prefix_len in [3, 2]:
        prefix = callsign[:prefix_len]
        if prefix in AIRLINES:
            return AIRLINES[prefix]
    
    return None


def get_country_from_icao(icao: str) -> str:
    """Ermittelt Land aus ICAO-Adresse."""
    if not icao:
        return None
    
    icao = icao.upper()
    
    # Prüfe verschiedene Präfix-Längen
    for prefix_len in [3, 2, 1]:
        prefix = icao[:prefix_len]
        if prefix in ICAO_COUNTRIES:
            return ICAO_COUNTRIES[prefix]
    
    return None


# Wichtige Flughäfen in Deutschland/Europa
AIRPORTS = {
    "EDDF": {"name": "Frankfurt", "city": "Frankfurt", "lat": 50.0379, "lon": 8.5622, "iata": "FRA"},
    "EDDM": {"name": "München", "city": "München", "lat": 48.3538, "lon": 11.7861, "iata": "MUC"},
    "EDDB": {"name": "Berlin Brandenburg", "city": "Berlin", "lat": 52.3667, "lon": 13.5033, "iata": "BER"},
    "EDDH": {"name": "Hamburg", "city": "Hamburg", "lat": 53.6304, "lon": 9.9882, "iata": "HAM"},
    "EDDK": {"name": "Köln/Bonn", "city": "Köln", "lat": 50.8659, "lon": 7.1427, "iata": "CGN"},
    "EDDS": {"name": "Stuttgart", "city": "Stuttgart", "lat": 48.6899, "lon": 9.2220, "iata": "STR"},
    "EDDL": {"name": "Düsseldorf", "city": "Düsseldorf", "lat": 51.2895, "lon": 6.7668, "iata": "DUS"},
    "EDDN": {"name": "Nürnberg", "city": "Nürnberg", "lat": 49.4987, "lon": 11.0669, "iata": "NUE"},
    "EDDP": {"name": "Leipzig/Halle", "city": "Leipzig", "lat": 51.4324, "lon": 12.2416, "iata": "LEJ"},
    "EDDW": {"name": "Bremen", "city": "Bremen", "lat": 53.0475, "lon": 8.7867, "iata": "BRE"},
    "LOWW": {"name": "Wien", "city": "Wien", "lat": 48.1103, "lon": 16.5697, "iata": "VIE"},
    "LSZH": {"name": "Zürich", "city": "Zürich", "lat": 47.4647, "lon": 8.5492, "iata": "ZRH"},
    "EHAM": {"name": "Amsterdam Schiphol", "city": "Amsterdam", "lat": 52.3105, "lon": 4.7683, "iata": "AMS"},
    "LFPG": {"name": "Paris CDG", "city": "Paris", "lat": 49.0097, "lon": 2.5479, "iata": "CDG"},
    "EGLL": {"name": "London Heathrow", "city": "London", "lat": 51.4700, "lon": -0.4543, "iata": "LHR"},
    "LEMD": {"name": "Madrid Barajas", "city": "Madrid", "lat": 40.4983, "lon": -3.5676, "iata": "MAD"},
    "LIRF": {"name": "Rom Fiumicino", "city": "Rom", "lat": 41.8003, "lon": 12.2389, "iata": "FCO"},
    "LEBL": {"name": "Barcelona", "city": "Barcelona", "lat": 41.2971, "lon": 2.0785, "iata": "BCN"},
    "EKCH": {"name": "Kopenhagen", "city": "Kopenhagen", "lat": 55.6180, "lon": 12.6508, "iata": "CPH"},
    "ESSA": {"name": "Stockholm Arlanda", "city": "Stockholm", "lat": 59.6519, "lon": 17.9186, "iata": "ARN"},
    "ENGM": {"name": "Oslo Gardermoen", "city": "Oslo", "lat": 60.1939, "lon": 11.1004, "iata": "OSL"},
    "EFHK": {"name": "Helsinki", "city": "Helsinki", "lat": 60.3172, "lon": 24.9633, "iata": "HEL"},
    "EPWA": {"name": "Warschau", "city": "Warschau", "lat": 52.1657, "lon": 20.9671, "iata": "WAW"},
    "LKPR": {"name": "Prag", "city": "Prag", "lat": 50.1008, "lon": 14.2600, "iata": "PRG"},
    "LHBP": {"name": "Budapest", "city": "Budapest", "lat": 47.4369, "lon": 19.2556, "iata": "BUD"},
    "LTFM": {"name": "Istanbul", "city": "Istanbul", "lat": 41.2753, "lon": 28.7519, "iata": "IST"},
    "OMDB": {"name": "Dubai", "city": "Dubai", "lat": 25.2528, "lon": 55.3644, "iata": "DXB"},
}


def find_nearest_airport(lat: float, lon: float, max_distance_km: float = 50) -> dict:
    """Findet den nächsten Flughafen."""
    import math
    
    def haversine(lat1, lon1, lat2, lon2):
        R = 6371  # Erdradius in km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c
    
    nearest = None
    min_dist = float('inf')
    
    for icao, airport in AIRPORTS.items():
        dist = haversine(lat, lon, airport["lat"], airport["lon"])
        if dist < min_dist and dist < max_distance_km:
            min_dist = dist
            nearest = {**airport, "icao": icao, "distance_km": round(dist, 1)}
    
    return nearest


# Squawk Codes mit Bedeutung
SQUAWK_MEANINGS = {
    "7500": {"meaning": "Hijacking", "severity": "critical", "color": "#ff0000"},
    "7600": {"meaning": "Radio Failure", "severity": "warning", "color": "#ff9900"},
    "7700": {"meaning": "Emergency", "severity": "critical", "color": "#ff0000"},
    "1200": {"meaning": "VFR", "severity": "info", "color": "#00ff00"},
    "2000": {"meaning": "Unassigned", "severity": "info", "color": "#888888"},
}


def get_squawk_info(squawk: str) -> dict:
    """Gibt Squawk-Bedeutung zurück."""
    if squawk in SQUAWK_MEANINGS:
        return SQUAWK_MEANINGS[squawk]
    return None


def enrich_aircraft_data(aircraft: dict) -> dict:
    """Reichert Flugzeugdaten mit Zusatzinformationen an."""
    enriched = aircraft.copy()
    
    # Airline Info
    airline = get_airline_info(aircraft.get("callsign"))
    if airline:
        enriched["airline"] = airline["name"]
        enriched["airline_country"] = airline["country"]
        enriched["airline_color"] = airline["color"]
        enriched["airline_logo"] = airline["logo"]
    
    # Squawk Info
    squawk_info = get_squawk_info(aircraft.get("squawk"))
    if squawk_info:
        enriched["squawk_meaning"] = squawk_info["meaning"]
        enriched["squawk_severity"] = squawk_info["severity"]
    
    # Nächster Flughafen (wenn am Boden oder niedrig)
    if aircraft.get("lat") and aircraft.get("lon"):
        alt = aircraft.get("altitude") or 0
        if alt < 5000 or aircraft.get("on_ground"):
            airport = find_nearest_airport(aircraft["lat"], aircraft["lon"])
            if airport:
                enriched["nearest_airport"] = airport
    
    # Flugphase bestimmen
    alt = aircraft.get("altitude", 0) or 0
    vrate = aircraft.get("vertical_rate", 0) or 0
    speed = aircraft.get("speed", 0) or 0
    
    if aircraft.get("on_ground") or alt == 0:
        if speed > 50:
            enriched["phase"] = "Takeoff Roll"
            enriched["phase_icon"] = "🛫"
        elif speed > 0:
            enriched["phase"] = "Taxiing"
            enriched["phase_icon"] = "🚕"
        else:
            enriched["phase"] = "Parked"
            enriched["phase_icon"] = "🅿️"
    elif alt < 10000:
        if vrate > 500:
            enriched["phase"] = "Climbing"
            enriched["phase_icon"] = "📈"
        elif vrate < -500:
            enriched["phase"] = "Descending"
            enriched["phase_icon"] = "📉"
        else:
            enriched["phase"] = "Low Altitude"
            enriched["phase_icon"] = "✈️"
    elif alt >= 10000:
        if vrate > 300:
            enriched["phase"] = "Climbing"
            enriched["phase_icon"] = "📈"
        elif vrate < -300:
            enriched["phase"] = "Descending"
            enriched["phase_icon"] = "📉"
        else:
            enriched["phase"] = "Cruise"
            enriched["phase_icon"] = "🛩️"
    
    return enriched
