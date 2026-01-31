import React from 'react'
import { Plane, Ship, Wifi, WifiOff } from 'lucide-react'

function StatsPanel({ aircraftCount, shipCount, connected }) {
  return (
    <div className="flex items-center gap-4">
      <div className="flex items-center gap-2 bg-sdr-dark/50 px-3 py-1.5 rounded-lg">
        <Plane className="w-4 h-4 text-sdr-accent" />
        <span className="font-mono font-bold text-white">{aircraftCount}</span>
      </div>
      
      <div className="flex items-center gap-2 bg-sdr-dark/50 px-3 py-1.5 rounded-lg">
        <Ship className="w-4 h-4 text-sdr-green" />
        <span className="font-mono font-bold text-white">{shipCount}</span>
      </div>
      
      <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg ${
        connected ? 'bg-green-500/20' : 'bg-red-500/20'
      }`}>
        {connected ? (
          <>
            <Wifi className="w-4 h-4 text-green-500" />
            <span className="text-sm text-green-500">Live</span>
          </>
        ) : (
          <>
            <WifiOff className="w-4 h-4 text-red-500" />
            <span className="text-sm text-red-500">Offline</span>
          </>
        )}
      </div>
    </div>
  )
}

export default StatsPanel
