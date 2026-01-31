import React from 'react'
import { Ship, Anchor, Navigation, MapPin } from 'lucide-react'

function ShipList({ ships, selectedItem, onItemClick }) {
  // Sortiere nach Geschwindigkeit
  const sortedShips = [...ships].sort((a, b) => (b.speed || 0) - (a.speed || 0))

  const getShipTypeColor = (type) => {
    if (type >= 60 && type < 70) return 'text-blue-400 bg-blue-500/20' // Passagier
    if (type >= 70 && type < 80) return 'text-orange-400 bg-orange-500/20' // Fracht
    if (type >= 80 && type < 90) return 'text-red-400 bg-red-500/20' // Tanker
    if (type >= 30 && type < 40) return 'text-cyan-400 bg-cyan-500/20' // Fischerei
    return 'text-green-400 bg-green-500/20'
  }

  const getStatusIcon = (status) => {
    if (status === 1 || status === 5) return <Anchor className="w-3 h-3 text-yellow-500" />
    if (status === 0) return <Navigation className="w-3 h-3 text-green-500" />
    return null
  }

  return (
    <div className="divide-y divide-slate-700/50">
      {sortedShips.length === 0 ? (
        <div className="p-6 text-center text-slate-500">
          <Ship className="w-12 h-12 mx-auto mb-3 opacity-30" />
          <p className="font-medium">Keine Schiffe erkannt</p>
          <p className="text-xs mt-1">Warte auf AIS Signale (162 MHz)...</p>
        </div>
      ) : (
        sortedShips.map((ship) => (
          <div
            key={ship.mmsi}
            onClick={() => onItemClick(ship)}
            className={`p-3 cursor-pointer transition-all hover:bg-slate-700/30 ${
              selectedItem?.mmsi === ship.mmsi ? 'bg-green-500/20 border-l-4 border-green-500' : ''
            }`}
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2">
                <div className={`p-2 rounded-lg ${getShipTypeColor(ship.ship_type).split(' ')[1]}`}>
                  <Ship className={`w-4 h-4 ${getShipTypeColor(ship.ship_type).split(' ')[0]}`} />
                </div>
                <div>
                  <div className="font-bold text-white text-sm">
                    {ship.name || 'Unbekannt'}
                  </div>
                  <div className="text-xs text-slate-500">
                    {ship.mmsi}
                  </div>
                </div>
              </div>
              
              <div className="flex items-center gap-2">
                {getStatusIcon(ship.status)}
                <div className="font-mono text-sm font-bold text-white">
                  {ship.speed || 0} kts
                </div>
              </div>
            </div>

            {/* Schiffstyp Badge */}
            <div className="mt-2">
              <span className={`text-[10px] px-2 py-0.5 rounded font-medium ${getShipTypeColor(ship.ship_type)}`}>
                {ship.ship_type_name || 'Unbekannt'}
              </span>
            </div>

            <div className="mt-2 grid grid-cols-3 gap-1">
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">Kurs</div>
                <div className="font-mono text-xs text-white">{ship.course?.toFixed(0) || '-'}°</div>
              </div>
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">HDG</div>
                <div className="font-mono text-xs text-white">{ship.heading?.toFixed(0) || '-'}°</div>
              </div>
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">Status</div>
                <div className="font-mono text-xs text-white truncate">{ship.status_name?.split(' ')[0] || '-'}</div>
              </div>
            </div>

            {ship.destination && (
              <div className="mt-2 text-xs">
                <span className="text-slate-500">→ </span>
                <span className="text-white font-medium">{ship.destination}</span>
              </div>
            )}

            {/* Position */}
            <div className="mt-2 flex items-center gap-1 text-[10px] text-slate-500">
              <MapPin className="w-3 h-3" />
              <span>{ship.lat?.toFixed(4)}, {ship.lon?.toFixed(4)}</span>
            </div>
          </div>
        ))
      )}
    </div>
  )
}

export default ShipList
