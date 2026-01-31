import React, { useState, useEffect, useCallback, useRef } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap, Circle, ZoomControl, Polyline } from 'react-leaflet'
import L from 'leaflet'
import { 
  Plane, Ship, Radio, Activity, Wifi, WifiOff, 
  ChevronLeft, ChevronRight, Layers, MapPin, Navigation,
  TrendingUp, TrendingDown, Minus, AlertTriangle, BarChart3,
  Anchor, Flag, Route, Clock, Gauge
} from 'lucide-react'

// Fix Leaflet icons
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

// Flugzeug-Icon mit Airline-Farbe
const createAircraftIcon = (heading = 0, onGround = false, selected = false, color = '#3b82f6') => {
  const iconColor = onGround ? '#64748b' : (selected ? '#fbbf24' : color)
  const size = selected ? 30 : 24
  return L.divIcon({
    className: 'aircraft-marker',
    html: `<svg width="${size}" height="${size}" viewBox="0 0 24 24" style="transform: rotate(${heading}deg); filter: drop-shadow(0 2px 4px rgba(0,0,0,0.5));">
      <path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z" 
        fill="${iconColor}" stroke="#0f172a" stroke-width="0.5"/>
    </svg>`,
    iconSize: [size, size],
    iconAnchor: [size/2, size/2],
  })
}

// Schiff-Icon mit Typ-Farbe
const createShipIcon = (heading = 0, color = '#22c55e', selected = false) => {
  const iconColor = selected ? '#fbbf24' : color
  const size = selected ? 24 : 18
  return L.divIcon({
    className: 'ship-marker',
    html: `<svg width="${size}" height="${size}" viewBox="0 0 24 24" style="transform: rotate(${heading}deg); filter: drop-shadow(0 2px 3px rgba(0,0,0,0.4));">
      <path d="M12 2L4 14l2 1-2 7h16l-2-7 2-1L12 2z" 
        fill="${iconColor}" stroke="#0f172a" stroke-width="0.5"/>
    </svg>`,
    iconSize: [size, size],
    iconAnchor: [size/2, size/2],
  })
}

// Flughafen-Icon
const createAirportIcon = () => {
  return L.divIcon({
    className: 'airport-marker',
    html: `<div style="background:#1e40af;width:8px;height:8px;border-radius:50%;border:2px solid #3b82f6;"></div>`,
    iconSize: [12, 12],
    iconAnchor: [6, 6],
  })
}

function MapController({ selectedItem }) {
  const map = useMap()
  useEffect(() => {
    if (selectedItem?.lat && selectedItem?.lon) {
      map.flyTo([selectedItem.lat, selectedItem.lon], 10, { duration: 0.5 })
    }
  }, [selectedItem, map])
  return null
}

// Detail-Panel Komponente für Flugzeuge
function AircraftDetail({ aircraft, onClose }) {
  if (!aircraft) return null
  
  const getPhaseColor = (phase) => {
    if (phase?.includes('Climb')) return 'text-green-400'
    if (phase?.includes('Descend')) return 'text-orange-400'
    if (phase?.includes('Cruise')) return 'text-blue-400'
    return 'text-slate-400'
  }
  
  return (
    <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-slate-900/95 backdrop-blur rounded-xl shadow-2xl border border-slate-700 p-4 z-[1000] min-w-[400px] max-w-[500px]">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 bg-blue-500/20 rounded-xl flex items-center justify-center text-2xl">
            {aircraft.airline_logo || '✈️'}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-xl text-white">{aircraft.callsign || aircraft.icao}</span>
              {aircraft.squawk_severity === 'critical' && (
                <span className="px-2 py-0.5 bg-red-500 text-white text-xs rounded animate-pulse">
                  {aircraft.squawk_meaning}
                </span>
              )}
            </div>
            <div className="text-sm text-slate-400">
              {aircraft.airline || 'Unknown Airline'} • {aircraft.country || 'Unknown'}
            </div>
          </div>
        </div>
        <button onClick={onClose} className="text-slate-400 hover:text-white text-xl">×</button>
      </div>
      
      {/* Flugphase */}
      {aircraft.phase && (
        <div className="mb-3 flex items-center gap-2">
          <span className="text-lg">{aircraft.phase_icon}</span>
          <span className={`font-medium ${getPhaseColor(aircraft.phase)}`}>{aircraft.phase}</span>
        </div>
      )}
      
      {/* Hauptdaten */}
      <div className="grid grid-cols-4 gap-2 mb-3">
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">Altitude</div>
          <div className="font-mono text-white font-bold">
            {aircraft.altitude ? `${(aircraft.altitude/1000).toFixed(1)}k` : 'GND'}
          </div>
          <div className="text-[10px] text-slate-500">ft</div>
        </div>
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">Speed</div>
          <div className="font-mono text-white font-bold">{aircraft.speed || '-'}</div>
          <div className="text-[10px] text-slate-500">kts</div>
        </div>
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">Heading</div>
          <div className="font-mono text-white font-bold">{aircraft.heading?.toFixed(0) || '-'}°</div>
        </div>
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">V/S</div>
          <div className={`font-mono font-bold ${aircraft.vertical_rate > 0 ? 'text-green-400' : aircraft.vertical_rate < 0 ? 'text-orange-400' : 'text-white'}`}>
            {aircraft.vertical_rate || 0}
          </div>
          <div className="text-[10px] text-slate-500">ft/m</div>
        </div>
      </div>
      
      {/* Details */}
      <div className="grid grid-cols-2 gap-2 text-sm">
        <div className="flex justify-between">
          <span className="text-slate-500">ICAO:</span>
          <span className="font-mono text-white">{aircraft.icao}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-slate-500">Squawk:</span>
          <span className={`font-mono ${aircraft.squawk_severity ? 'text-red-400 font-bold' : 'text-white'}`}>
            {aircraft.squawk || '-'}
          </span>
        </div>
        {aircraft.nearest_airport && (
          <div className="col-span-2 flex justify-between">
            <span className="text-slate-500">Nearest Airport:</span>
            <span className="text-white">{aircraft.nearest_airport.name} ({aircraft.nearest_airport.distance_km}km)</span>
          </div>
        )}
      </div>
      
      {/* Position */}
      <div className="mt-2 pt-2 border-t border-slate-700 text-xs text-slate-500 flex items-center gap-1">
        <MapPin className="w-3 h-3" />
        {aircraft.lat?.toFixed(4)}, {aircraft.lon?.toFixed(4)}
      </div>
    </div>
  )
}

// Detail-Panel für Schiffe
function ShipDetail({ ship, onClose }) {
  if (!ship) return null
  
  return (
    <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-slate-900/95 backdrop-blur rounded-xl shadow-2xl border border-slate-700 p-4 z-[1000] min-w-[380px]">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl" style={{backgroundColor: ship.ship_color + '30'}}>
            {ship.status_icon || '🚢'}
          </div>
          <div>
            <div className="font-bold text-xl text-white">{ship.name}</div>
            <div className="text-sm text-slate-400">{ship.ship_type_name}</div>
          </div>
        </div>
        <button onClick={onClose} className="text-slate-400 hover:text-white text-xl">×</button>
      </div>
      
      {/* Route */}
      {ship.origin && ship.destination && (
        <div className="mb-3 flex items-center gap-2 text-sm">
          <Flag className="w-4 h-4 text-green-400" />
          <span className="text-white">{ship.origin}</span>
          <Route className="w-4 h-4 text-slate-500" />
          <span className="text-white">{ship.destination}</span>
        </div>
      )}
      
      {/* Hauptdaten */}
      <div className="grid grid-cols-3 gap-2 mb-3">
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">Speed</div>
          <div className="font-mono text-white font-bold">{ship.speed}</div>
          <div className="text-[10px] text-slate-500">kts</div>
        </div>
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">Course</div>
          <div className="font-mono text-white font-bold">{ship.course?.toFixed(0)}°</div>
        </div>
        <div className="bg-slate-800 rounded-lg p-2 text-center">
          <div className="text-[10px] text-slate-500 uppercase">Status</div>
          <div className="text-white text-xs">{ship.status_name}</div>
        </div>
      </div>
      
      {/* Details */}
      <div className="grid grid-cols-2 gap-2 text-sm">
        <div className="flex justify-between">
          <span className="text-slate-500">MMSI:</span>
          <span className="font-mono text-white">{ship.mmsi}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-slate-500">Callsign:</span>
          <span className="font-mono text-white">{ship.callsign || '-'}</span>
        </div>
      </div>
    </div>
  )
}

// Statistik-Panel
function StatsPanel({ aircraft, ships }) {
  const [analytics, setAnalytics] = useState(null)
  
  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await fetch('/api/analytics')
        const data = await res.json()
        setAnalytics(data)
      } catch (e) {}
    }
    fetchAnalytics()
    const interval = setInterval(fetchAnalytics, 10000)
    return () => clearInterval(interval)
  }, [])
  
  const topAirlines = analytics?.aircraft?.airlines ? 
    Object.entries(analytics.aircraft.airlines).slice(0, 5) : []
  
  return (
    <div className="p-3 space-y-4">
      <div className="flex items-center gap-2 text-slate-300 font-medium">
        <BarChart3 className="w-4 h-4" />
        Live Statistiken
      </div>
      
      {/* Flugzeuge */}
      <div className="bg-slate-800/50 rounded-lg p-3">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-slate-400">Flugzeuge</span>
          <span className="font-mono text-blue-400 font-bold">{aircraft.length}</span>
        </div>
        <div className="flex gap-2 text-xs">
          <span className="px-2 py-1 bg-blue-500/20 text-blue-400 rounded">
            {analytics?.aircraft?.in_air || 0} in Luft
          </span>
          <span className="px-2 py-1 bg-slate-600/50 text-slate-400 rounded">
            {analytics?.aircraft?.on_ground || 0} am Boden
          </span>
        </div>
      </div>
      
      {/* Top Airlines */}
      {topAirlines.length > 0 && (
        <div className="bg-slate-800/50 rounded-lg p-3">
          <div className="text-sm text-slate-400 mb-2">Top Airlines</div>
          <div className="space-y-1">
            {topAirlines.map(([name, count]) => (
              <div key={name} className="flex justify-between text-xs">
                <span className="text-white truncate">{name}</span>
                <span className="text-slate-400 font-mono">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {/* Schiffe */}
      <div className="bg-slate-800/50 rounded-lg p-3">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-slate-400">Schiffe</span>
          <span className="font-mono text-green-400 font-bold">{ships.length}</span>
        </div>
        {analytics?.ships?.types && (
          <div className="flex flex-wrap gap-1 text-xs">
            {Object.entries(analytics.ships.types).map(([type, count]) => (
              <span key={type} className="px-2 py-0.5 bg-green-500/20 text-green-400 rounded">
                {type}: {count}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

// Flugzeug-Liste
function AircraftList({ aircraft, selectedItem, onItemClick }) {
  const sorted = [...aircraft].sort((a, b) => (b.altitude || 0) - (a.altitude || 0))
  
  return (
    <div className="divide-y divide-slate-700/50 max-h-[calc(100vh-300px)] overflow-auto">
      {sorted.length === 0 ? (
        <div className="p-6 text-center text-slate-500">
          <Plane className="w-10 h-10 mx-auto mb-2 opacity-30" />
          <p>Lade Flugdaten...</p>
        </div>
      ) : (
        sorted.map((ac) => (
          <div
            key={ac.icao}
            onClick={() => onItemClick(ac)}
            className={`p-2.5 cursor-pointer transition-all hover:bg-slate-700/30 ${
              selectedItem?.icao === ac.icao ? 'bg-blue-500/20 border-l-2 border-blue-500' : ''
            }`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="text-lg">{ac.airline_logo || '✈️'}</span>
                <div>
                  <div className="font-mono font-bold text-white text-sm">{ac.callsign || ac.icao}</div>
                  <div className="text-[10px] text-slate-500">{ac.airline || ac.country}</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-mono text-sm text-white">
                  {ac.altitude ? `${(ac.altitude/1000).toFixed(0)}k` : 'GND'}
                </div>
                <div className="text-[10px] text-slate-500">{ac.speed || 0} kts</div>
              </div>
            </div>
            {ac.phase && (
              <div className="mt-1 text-[10px] text-slate-400">
                {ac.phase_icon} {ac.phase}
              </div>
            )}
          </div>
        ))
      )}
    </div>
  )
}

// Schiffs-Liste
function ShipList({ ships, selectedItem, onItemClick, aisConnected }) {
  return (
    <div className="divide-y divide-slate-700/50 max-h-[calc(100vh-300px)] overflow-auto">
      {ships.length === 0 ? (
        <div className="p-6 text-center text-slate-500">
          <Ship className="w-10 h-10 mx-auto mb-2 opacity-30" />
          <p className="font-medium">Keine Schiffe (nur Live-Daten)</p>
          {!aisConnected && (
            <p className="text-xs mt-3 text-slate-400 max-w-[260px] mx-auto">
              AIS-catcher starten: <code className="bg-slate-800 px-1 rounded text-[10px]">AIS-catcher -S 5010 -S json_full</code>
            </p>
          )}
        </div>
      ) : (
        ships.map((ship) => (
          <div
            key={ship.mmsi}
            onClick={() => onItemClick(ship)}
            className={`p-2.5 cursor-pointer transition-all hover:bg-slate-700/30 ${
              selectedItem?.mmsi === ship.mmsi ? 'bg-green-500/20 border-l-2 border-green-500' : ''
            }`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="text-lg">{ship.status_icon || '🚢'}</span>
                <div>
                  <div className="font-bold text-white text-sm">{ship.name}</div>
                  <div className="text-[10px]" style={{color: ship.ship_color}}>{ship.ship_type_name}</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-mono text-sm text-white">{ship.speed} kts</div>
                <div className="text-[10px] text-slate-500">{ship.course?.toFixed(0)}°</div>
              </div>
            </div>
            {ship.destination && (
              <div className="mt-1 text-[10px] text-slate-400">
                → {ship.destination}
              </div>
            )}
          </div>
        ))
      )}
    </div>
  )
}

// Haupt-App
function App() {
  const [aircraft, setAircraft] = useState([])
  const [ships, setShips] = useState([])
  const [airports, setAirports] = useState([])
  const [stats, setStats] = useState({})
  const [aisConnected, setAisConnected] = useState(false)
  const [connected, setConnected] = useState(false)
  const [activeTab, setActiveTab] = useState('aircraft')
  const [selectedItem, setSelectedItem] = useState(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [showAircraft, setShowAircraft] = useState(true)
  const [showShips, setShowShips] = useState(true)
  const [showAirports, setShowAirports] = useState(false)
  const [mapStyle, setMapStyle] = useState('dark')
  const wsRef = useRef(null)

  const connectWebSocket = useCallback(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws`)
    wsRef.current = ws

    ws.onopen = () => setConnected(true)
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'init' || data.type === 'update') {
          if (data.aircraft) setAircraft(data.aircraft)
          if (data.ships) setShips(data.ships)
          if (data.airports) setAirports(data.airports)
          if (data.stats) {
            setStats(data.stats)
            if (data.stats.ais_connected !== undefined) setAisConnected(data.stats.ais_connected)
          }
          if (data.ais_connected !== undefined) setAisConnected(data.ais_connected)
        }
        if (data.type === 'ping') ws.send(JSON.stringify({ type: 'pong' }))
      } catch (e) {}
    }
    ws.onclose = () => {
      setConnected(false)
      setTimeout(connectWebSocket, 3000)
    }
  }, [])

  useEffect(() => {
    connectWebSocket()
    return () => wsRef.current?.close()
  }, [connectWebSocket])

  const handleItemClick = (item) => {
    setSelectedItem(prev => 
      (prev?.icao === item.icao || prev?.mmsi === item.mmsi) ? null : item
    )
  }

  const mapTiles = {
    dark: 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
    satellite: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    light: 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
  }

  return (
    <div className="h-screen flex flex-col bg-slate-900 overflow-hidden">
      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700 px-4 py-2 flex items-center justify-between z-50">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
            <Radio className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white">RTL-SDR Live Tracker</h1>
            <p className="text-[10px] text-slate-400">ADS-B Live • AIS Live • Keine Simulation</p>
          </div>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="hidden md:flex items-center gap-3">
            <div className="flex items-center gap-2 px-3 py-1 bg-blue-500/20 rounded-lg">
              <Plane className="w-4 h-4 text-blue-400" />
              <span className="font-mono text-blue-400 font-bold">{aircraft.length}</span>
            </div>
            <div className="flex items-center gap-2 px-3 py-1 bg-green-500/20 rounded-lg">
              <Ship className="w-4 h-4 text-green-400" />
              <span className="font-mono text-green-400 font-bold">{ships.length}</span>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <div className={`flex items-center gap-2 px-2 py-1 rounded-lg text-xs ${aisConnected ? 'bg-green-500/20 text-green-400' : 'bg-slate-600/50 text-slate-400'}`} title="AIS-Empfänger (AIS-catcher TCP)">
              <Ship className="w-3 h-3" />
              <span>{aisConnected ? 'AIS Live' : 'AIS aus'}</span>
            </div>
            <div className={`flex items-center gap-2 px-3 py-1 rounded-lg ${connected ? 'bg-green-500/20' : 'bg-red-500/20'}`}>
              {connected ? (
                <><span className="relative flex h-2 w-2"><span className="animate-ping absolute h-full w-full rounded-full bg-green-400 opacity-75"></span><span className="relative rounded-full h-2 w-2 bg-green-500"></span></span><span className="text-sm text-green-400">LIVE</span></>
              ) : (
                <><WifiOff className="w-4 h-4 text-red-400" /><span className="text-sm text-red-400">Offline</span></>
              )}
            </div>
          </div>
        </div>
      </header>

      <div className="flex-1 flex overflow-hidden relative">
        {/* Sidebar Toggle */}
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="absolute top-1/2 -translate-y-1/2 z-50 bg-slate-800 hover:bg-slate-700 p-1 rounded-r-lg border border-l-0 border-slate-600"
          style={{ left: sidebarOpen ? '300px' : '0' }}
        >
          {sidebarOpen ? <ChevronLeft className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>

        {/* Sidebar */}
        <aside className={`${sidebarOpen ? 'w-[300px]' : 'w-0'} bg-slate-800 border-r border-slate-700 flex flex-col transition-all duration-300 overflow-hidden z-40`}>
          <div className="flex border-b border-slate-700 shrink-0">
            {[
              { id: 'aircraft', icon: Plane, count: aircraft.length, color: 'blue' },
              { id: 'ships', icon: Ship, count: ships.length, color: 'green' },
              { id: 'stats', icon: BarChart3, count: null, color: 'purple' },
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex-1 px-2 py-2 flex items-center justify-center gap-1 text-sm transition-all
                  ${activeTab === tab.id ? `bg-${tab.color}-500/20 text-${tab.color}-400 border-b-2 border-${tab.color}-400` : 'text-slate-400 hover:text-white'}`}
              >
                <tab.icon className="w-4 h-4" />
                {tab.count !== null && <span className="font-mono text-xs">{tab.count}</span>}
              </button>
            ))}
          </div>

          <div className="flex-1 overflow-auto">
            {activeTab === 'aircraft' && <AircraftList aircraft={aircraft} selectedItem={selectedItem} onItemClick={handleItemClick} />}
            {activeTab === 'ships' && <ShipList ships={ships} selectedItem={selectedItem} onItemClick={handleItemClick} aisConnected={aisConnected} />}
            {activeTab === 'stats' && <StatsPanel aircraft={aircraft} ships={ships} />}
          </div>
        </aside>

        {/* Map */}
        <main className="flex-1 relative">
          <MapContainer center={[51.0, 10.0]} zoom={6} className="h-full w-full" zoomControl={false}>
            <TileLayer url={mapTiles[mapStyle]} attribution="&copy; OSM" />
            <ZoomControl position="bottomleft" />
            <MapController selectedItem={selectedItem} />
            
            {/* Flughäfen */}
            {showAirports && airports.map(ap => (
              <Marker key={ap.icao} position={[ap.lat, ap.lon]} icon={createAirportIcon()}>
                <Popup><div className="text-sm"><strong>{ap.name}</strong><br/>{ap.iata} / {ap.icao}</div></Popup>
              </Marker>
            ))}
            
            {/* Flugzeuge */}
            {showAircraft && aircraft.map(ac => ac.lat && ac.lon && (
              <React.Fragment key={ac.icao}>
                <Marker
                  position={[ac.lat, ac.lon]}
                  icon={createAircraftIcon(ac.heading || 0, ac.on_ground, selectedItem?.icao === ac.icao, ac.airline_color)}
                  eventHandlers={{ click: () => handleItemClick(ac) }}
                />
                {selectedItem?.icao === ac.icao && (
                  <Circle center={[ac.lat, ac.lon]} radius={8000} pathOptions={{ color: '#fbbf24', weight: 2, fillOpacity: 0.1 }} />
                )}
              </React.Fragment>
            ))}

            {/* Schiffe */}
            {showShips && ships.map(ship => ship.lat && ship.lon && (
              <React.Fragment key={ship.mmsi}>
                <Marker
                  position={[ship.lat, ship.lon]}
                  icon={createShipIcon(ship.heading || ship.course || 0, ship.ship_color, selectedItem?.mmsi === ship.mmsi)}
                  eventHandlers={{ click: () => handleItemClick(ship) }}
                />
                {selectedItem?.mmsi === ship.mmsi && (
                  <Circle center={[ship.lat, ship.lon]} radius={3000} pathOptions={{ color: '#fbbf24', weight: 2, fillOpacity: 0.1 }} />
                )}
              </React.Fragment>
            ))}
          </MapContainer>

          {/* Layer Controls */}
          <div className="absolute top-4 right-4 bg-slate-800/95 backdrop-blur rounded-lg shadow-xl border border-slate-700 z-[1000]">
            <div className="px-3 py-2 border-b border-slate-700 flex items-center gap-2">
              <Layers className="w-4 h-4 text-slate-400" />
              <span className="text-xs font-medium">Layer</span>
            </div>
            <div className="p-2 space-y-1">
              {[
                { label: 'Flugzeuge', checked: showAircraft, onChange: setShowAircraft, icon: Plane, color: 'blue' },
                { label: 'Schiffe', checked: showShips, onChange: setShowShips, icon: Ship, color: 'green' },
                { label: 'Flughäfen', checked: showAirports, onChange: setShowAirports, icon: MapPin, color: 'purple' },
              ].map(layer => (
                <label key={layer.label} className="flex items-center gap-2 px-2 py-1 rounded hover:bg-slate-700/50 cursor-pointer text-xs">
                  <input type="checkbox" checked={layer.checked} onChange={e => layer.onChange(e.target.checked)} className="rounded" />
                  <layer.icon className={`w-3 h-3 text-${layer.color}-400`} />
                  <span>{layer.label}</span>
                </label>
              ))}
            </div>
            <div className="px-2 pb-2">
              <select value={mapStyle} onChange={e => setMapStyle(e.target.value)} className="w-full text-xs bg-slate-700 border-0 rounded px-2 py-1">
                <option value="dark">Dark</option>
                <option value="satellite">Satellit</option>
                <option value="light">Light</option>
              </select>
            </div>
          </div>

          {/* Detail Panels */}
          {selectedItem?.icao && <AircraftDetail aircraft={selectedItem} onClose={() => setSelectedItem(null)} />}
          {selectedItem?.mmsi && <ShipDetail ship={selectedItem} onClose={() => setSelectedItem(null)} />}
        </main>
      </div>
    </div>
  )
}

export default App
