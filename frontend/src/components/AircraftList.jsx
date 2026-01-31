import React from 'react'
import { Plane, ArrowUp, ArrowDown, Minus, MapPin } from 'lucide-react'

function AircraftList({ aircraft, selectedItem, onItemClick }) {
  // Sortiere nach Höhe (höchste zuerst)
  const sortedAircraft = [...aircraft].sort((a, b) => (b.altitude || 0) - (a.altitude || 0))

  const getVerticalRateIcon = (rate) => {
    if (!rate || Math.abs(rate) < 100) return <Minus className="w-3 h-3 text-slate-500" />
    if (rate > 0) return <ArrowUp className="w-3 h-3 text-green-500" />
    return <ArrowDown className="w-3 h-3 text-orange-500" />
  }

  const formatAltitude = (alt) => {
    if (!alt || alt === 0) return 'GND'
    if (alt < 1000) return `${alt} ft`
    return `${(alt / 1000).toFixed(1)}k ft`
  }

  const getAltitudeColor = (alt) => {
    if (!alt || alt === 0) return 'text-slate-400'
    if (alt < 10000) return 'text-green-400'
    if (alt < 25000) return 'text-blue-400'
    if (alt < 35000) return 'text-purple-400'
    return 'text-pink-400'
  }

  return (
    <div className="divide-y divide-slate-700/50">
      {sortedAircraft.length === 0 ? (
        <div className="p-6 text-center text-slate-500">
          <Plane className="w-12 h-12 mx-auto mb-3 opacity-30" />
          <p className="font-medium">Keine Flugzeuge erkannt</p>
          <p className="text-xs mt-1">Warte auf ADS-B Signale (1090 MHz)...</p>
        </div>
      ) : (
        sortedAircraft.map((ac) => (
          <div
            key={ac.icao}
            onClick={() => onItemClick(ac)}
            className={`p-3 cursor-pointer transition-all hover:bg-slate-700/30 ${
              selectedItem?.icao === ac.icao ? 'bg-blue-500/20 border-l-4 border-blue-500' : ''
            }`}
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2">
                <div className={`p-2 rounded-lg ${ac.on_ground ? 'bg-slate-600/50' : 'bg-blue-500/20'}`}>
                  <Plane className={`w-4 h-4 ${ac.on_ground ? 'text-slate-400' : 'text-blue-400'}`} 
                    style={{ transform: `rotate(${(ac.heading || 0) - 45}deg)` }}
                  />
                </div>
                <div>
                  <div className="font-mono font-bold text-white text-sm">
                    {ac.callsign || ac.icao}
                  </div>
                  <div className="text-xs text-slate-500">
                    {ac.airline || ac.icao}
                  </div>
                </div>
              </div>
              
              <div className="flex items-center gap-2">
                {getVerticalRateIcon(ac.vertical_rate)}
                <div className={`font-mono text-sm font-bold ${getAltitudeColor(ac.altitude)}`}>
                  {formatAltitude(ac.altitude)}
                </div>
              </div>
            </div>

            <div className="mt-2 grid grid-cols-4 gap-1">
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">Speed</div>
                <div className="font-mono text-xs text-white">{ac.speed || '-'}</div>
              </div>
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">HDG</div>
                <div className="font-mono text-xs text-white">{ac.heading?.toFixed(0) || '-'}°</div>
              </div>
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">V/S</div>
                <div className={`font-mono text-xs ${ac.vertical_rate > 0 ? 'text-green-400' : ac.vertical_rate < 0 ? 'text-orange-400' : 'text-white'}`}>
                  {ac.vertical_rate || 0}
                </div>
              </div>
              <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                <div className="text-[10px] text-slate-500 uppercase">SQK</div>
                <div className={`font-mono text-xs ${
                  ac.squawk === '7500' || ac.squawk === '7600' || ac.squawk === '7700' 
                    ? 'text-red-500 font-bold animate-pulse' 
                    : 'text-white'
                }`}>
                  {ac.squawk || '-'}
                </div>
              </div>
            </div>

            {/* Position */}
            <div className="mt-2 flex items-center gap-1 text-[10px] text-slate-500">
              <MapPin className="w-3 h-3" />
              <span>{ac.lat?.toFixed(4)}, {ac.lon?.toFixed(4)}</span>
            </div>
          </div>
        ))
      )}
    </div>
  )
}

export default AircraftList
