"""
Datenbank-Setup und Models für die RTL-SDR Web App.
Speichert ADS-B, AIS und Wetterdaten für 1 Woche.
"""
import asyncio
from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean, Text, create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.future import select
from sqlalchemy import delete

from config import DATABASE_URL, DATA_RETENTION_DAYS, BASE_DIR

# Datenverzeichnis erstellen
(BASE_DIR / "data").mkdir(exist_ok=True)

Base = declarative_base()


class Aircraft(Base):
    """ADS-B Flugzeugdaten."""
    __tablename__ = "aircraft"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    icao = Column(String(6), index=True)  # ICAO 24-bit Adresse (hex)
    callsign = Column(String(8), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    altitude = Column(Integer, nullable=True)  # Fuß
    speed = Column(Float, nullable=True)  # Knoten
    heading = Column(Float, nullable=True)  # Grad
    vertical_rate = Column(Integer, nullable=True)  # ft/min
    squawk = Column(String(4), nullable=True)
    on_ground = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "icao": self.icao,
            "callsign": self.callsign,
            "lat": self.latitude,
            "lon": self.longitude,
            "altitude": self.altitude,
            "speed": self.speed,
            "heading": self.heading,
            "vertical_rate": self.vertical_rate,
            "squawk": self.squawk,
            "on_ground": self.on_ground,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class Ship(Base):
    """AIS Schiffsdaten."""
    __tablename__ = "ships"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mmsi = Column(String(9), index=True)  # Maritime Mobile Service Identity
    name = Column(String(20), nullable=True)
    callsign = Column(String(7), nullable=True)
    ship_type = Column(Integer, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    speed = Column(Float, nullable=True)  # Knoten
    course = Column(Float, nullable=True)  # Grad
    heading = Column(Float, nullable=True)  # Grad
    destination = Column(String(20), nullable=True)
    status = Column(Integer, nullable=True)  # Navigation status
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "mmsi": self.mmsi,
            "name": self.name,
            "callsign": self.callsign,
            "ship_type": self.ship_type,
            "lat": self.latitude,
            "lon": self.longitude,
            "speed": self.speed,
            "course": self.course,
            "heading": self.heading,
            "destination": self.destination,
            "status": self.status,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class WeatherData(Base):
    """NOAA Wetterdaten."""
    __tablename__ = "weather"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    satellite = Column(String(10))  # NOAA 15, 18, 19
    frequency_mhz = Column(Float)
    signal_strength = Column(Float, nullable=True)  # dB
    image_path = Column(String(255), nullable=True)
    pass_start = Column(DateTime, nullable=True)
    pass_end = Column(DateTime, nullable=True)
    max_elevation = Column(Float, nullable=True)  # Grad
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "satellite": self.satellite,
            "frequency_mhz": self.frequency_mhz,
            "signal_strength": self.signal_strength,
            "image_path": self.image_path,
            "pass_start": self.pass_start.isoformat() if self.pass_start else None,
            "pass_end": self.pass_end.isoformat() if self.pass_end else None,
            "max_elevation": self.max_elevation,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class SpectrumData(Base):
    """Spektrumdaten für Visualisierung."""
    __tablename__ = "spectrum"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    frequency_mhz = Column(Float, index=True)
    power_db = Column(Float)
    source = Column(String(20))  # adsb, ais, noaa
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


# Async Engine und Session
engine = create_async_engine(DATABASE_URL, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Initialisiert die Datenbank und erstellt Tabellen."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Datenbank initialisiert.")


async def cleanup_old_data():
    """Löscht Daten älter als DATA_RETENTION_DAYS."""
    cutoff = datetime.utcnow() - timedelta(days=DATA_RETENTION_DAYS)
    async with async_session() as session:
        for model in [Aircraft, Ship, WeatherData, SpectrumData]:
            stmt = delete(model).where(model.timestamp < cutoff)
            await session.execute(stmt)
        await session.commit()
    print(f"Alte Daten gelöscht (älter als {DATA_RETENTION_DAYS} Tage).")


async def get_recent_aircraft(minutes: int = 5) -> List[dict]:
    """Holt aktuelle Flugzeuge der letzten X Minuten."""
    cutoff = datetime.utcnow() - timedelta(minutes=minutes)
    async with async_session() as session:
        # Gruppiere nach ICAO, hole neuesten Eintrag
        subq = select(Aircraft).where(Aircraft.timestamp > cutoff)
        result = await session.execute(subq)
        aircraft = result.scalars().all()
        
        # Dedupliziere nach ICAO (neuester Eintrag)
        latest = {}
        for ac in aircraft:
            if ac.icao not in latest or ac.timestamp > latest[ac.icao].timestamp:
                latest[ac.icao] = ac
        
        return [ac.to_dict() for ac in latest.values()]


async def get_recent_ships(minutes: int = 30) -> List[dict]:
    """Holt aktuelle Schiffe der letzten X Minuten."""
    cutoff = datetime.utcnow() - timedelta(minutes=minutes)
    async with async_session() as session:
        subq = select(Ship).where(Ship.timestamp > cutoff)
        result = await session.execute(subq)
        ships = result.scalars().all()
        
        # Dedupliziere nach MMSI
        latest = {}
        for ship in ships:
            if ship.mmsi not in latest or ship.timestamp > latest[ship.mmsi].timestamp:
                latest[ship.mmsi] = ship
        
        return [ship.to_dict() for ship in latest.values()]


async def save_aircraft(data: dict):
    """Speichert Flugzeugdaten."""
    async with async_session() as session:
        aircraft = Aircraft(
            icao=data.get("icao"),
            callsign=data.get("callsign"),
            latitude=data.get("lat"),
            longitude=data.get("lon"),
            altitude=data.get("altitude"),
            speed=data.get("speed"),
            heading=data.get("heading"),
            vertical_rate=data.get("vertical_rate"),
            squawk=data.get("squawk"),
            on_ground=data.get("on_ground", False),
        )
        session.add(aircraft)
        await session.commit()


async def save_ship(data: dict):
    """Speichert Schiffsdaten."""
    async with async_session() as session:
        ship = Ship(
            mmsi=data.get("mmsi"),
            name=data.get("name"),
            callsign=data.get("callsign"),
            ship_type=data.get("ship_type"),
            latitude=data.get("lat"),
            longitude=data.get("lon"),
            speed=data.get("speed"),
            course=data.get("course"),
            heading=data.get("heading"),
            destination=data.get("destination"),
            status=data.get("status"),
        )
        session.add(ship)
        await session.commit()
