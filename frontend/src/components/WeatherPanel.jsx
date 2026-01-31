import React, { useState, useEffect } from 'react'
import { Satellite, Signal, Clock, Radio, Zap } from 'lucide-react'

function WeatherPanel({ weather }) {
  const [nextPasses, setNextPasses] = useState([])

  useEffect(() => {
    fetch('/api/weather')
      .then(res => res.json())
      .then(data => {
        if (data.next_passes) {
          setNextPasses(data.next_passes)
        }
      })
      .catch(err => console.error('Fehler:', err))
  }, [])

  const formatTime = (isoString) => {
    if (!isoString) return '-'
    const date = new Date(isoString)
    return date.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' })
  }

  const getSignalBar = (strength) => {
    const normalized = Math.max(0, Math.min(100, (strength + 90) * 2))
    return (
      <div className="w-full h-2 bg-slate-700 rounded-full overflow-hidden">
        <div 
          className={`h-full transition-all duration-300 ${
            normalized > 60 ? 'bg-green-500' : normalized > 30 ? 'bg-yellow-500' : 'bg-red-500'
          }`}
          style={{ width: `${normalized}%` }}
        />
      </div>
    )
  }

  return (
    <div className="p-3 space-y-4">
      {/* Aktive Satelliten */}
      <div>
        <h3 className="text-sm font-medium text-slate-300 mb-3 flex items-center gap-2">
          <Signal className="w-4 h-4 text-purple-400" />
          Aktive Satelliten
        </h3>
        
        {weather.length === 0 ? (
          <div className="text-center text-slate-500 py-6">
            <Satellite className="w-10 h-10 mx-auto mb-2 opacity-30" />
            <p className="text-sm">Kein Signal aktiv</p>
            <p className="text-xs mt-1">Warte auf NOAA Überflug...</p>
          </div>
        ) : (
          <div className="space-y-3">
            {weather.map((sat) => (
              <div 
                key={sat.satellite}
                className="bg-gradient-to-r from-purple-500/10 to-transparent rounded-lg p-3 border border-purple-500/20"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <div className="relative">
                      <Satellite className="w-5 h-5 text-purple-400" />
                      {sat.status === 'receiving' && (
                        <span className="absolute -top-1 -right-1 flex h-2 w-2">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                          <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                        </span>
                      )}
                    </div>
                    <span className="font-bold text-white">{sat.satellite}</span>
                  </div>
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                    sat.status === 'receiving' 
                      ? 'bg-green-500/20 text-green-400' 
                      : 'bg-yellow-500/20 text-yellow-400'
                  }`}>
                    {sat.status === 'receiving' ? '● RX' : '○ Weak'}
                  </span>
                </div>
                
                {/* Signal Strength Bar */}
                <div className="mb-2">
                  <div className="flex justify-between text-[10px] text-slate-400 mb-1">
                    <span>Signal</span>
                    <span>{sat.signal_strength?.toFixed(1)} dB</span>
                  </div>
                  {getSignalBar(sat.signal_strength)}
                </div>
                
                <div className="grid grid-cols-3 gap-2 text-xs">
                  <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                    <div className="text-[9px] text-slate-500">FREQ</div>
                    <div className="text-purple-300 font-mono">{sat.frequency_mhz}</div>
                  </div>
                  <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                    <div className="text-[9px] text-slate-500">EL</div>
                    <div className="text-white font-mono">{sat.elevation?.toFixed(0)}°</div>
                  </div>
                  <div className="bg-sdr-dark/50 rounded px-2 py-1 text-center">
                    <div className="text-[9px] text-slate-500">AZ</div>
                    <div className="text-white font-mono">{sat.azimuth?.toFixed(0)}°</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Nächste Überflüge */}
      <div>
        <h3 className="text-sm font-medium text-slate-300 mb-3 flex items-center gap-2">
          <Clock className="w-4 h-4 text-blue-400" />
          Nächste Überflüge
        </h3>
        
        <div className="space-y-2 max-h-48 overflow-auto">
          {nextPasses.map((pass, idx) => (
            <div 
              key={idx}
              className="bg-sdr-dark/50 rounded-lg p-2 text-xs flex items-center justify-between hover:bg-slate-700/50 transition-colors"
            >
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${
                  pass.satellite.includes('15') ? 'bg-purple-500' :
                  pass.satellite.includes('18') ? 'bg-blue-500' : 'bg-green-500'
                }`}></div>
                <div>
                  <div className="font-medium text-white">{pass.satellite}</div>
                  <div className="text-slate-500">{formatTime(pass.pass_start)}</div>
                </div>
              </div>
              <div className="text-right">
                <div className="text-white font-mono">{pass.max_elevation}° max</div>
                <div className="text-slate-500">{pass.direction}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Info Box */}
      <div className="bg-gradient-to-r from-purple-500/10 to-blue-500/10 rounded-lg p-3 border border-purple-500/20">
        <div className="flex items-center gap-2 mb-2">
          <Radio className="w-4 h-4 text-purple-400" />
          <span className="text-xs font-medium text-purple-300">NOAA APT Frequenzen</span>
        </div>
        <div className="grid grid-cols-3 gap-2 text-[10px]">
          <div className="text-center">
            <div className="text-slate-400">NOAA 15</div>
            <div className="text-white font-mono">137.62</div>
          </div>
          <div className="text-center">
            <div className="text-slate-400">NOAA 18</div>
            <div className="text-white font-mono">137.51</div>
          </div>
          <div className="text-center">
            <div className="text-slate-400">NOAA 19</div>
            <div className="text-white font-mono">137.10</div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default WeatherPanel
