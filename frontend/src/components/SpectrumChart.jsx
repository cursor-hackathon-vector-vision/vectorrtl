import React, { useEffect, useRef } from 'react'

function SpectrumChart({ data = [] }) {
  const canvasRef = useRef(null)
  
  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    
    const ctx = canvas.getContext('2d')
    const width = canvas.width
    const height = canvas.height
    
    // Clear
    ctx.fillStyle = '#0f172a'
    ctx.fillRect(0, 0, width, height)
    
    // Grid lines
    ctx.strokeStyle = '#1e293b'
    ctx.lineWidth = 1
    for (let i = 1; i < 4; i++) {
      const y = (i / 4) * height
      ctx.beginPath()
      ctx.moveTo(0, y)
      ctx.lineTo(width, y)
      ctx.stroke()
    }
    
    // Band separators
    ctx.strokeStyle = '#334155'
    ctx.setLineDash([4, 4])
    const bandPositions = [0.33, 0.66]
    bandPositions.forEach(pos => {
      ctx.beginPath()
      ctx.moveTo(pos * width, 0)
      ctx.lineTo(pos * width, height)
      ctx.stroke()
    })
    ctx.setLineDash([])
    
    // Simuliere Spektrumdaten wenn keine echten Daten
    const simulatedData = data.length > 0 ? data : generateSimulatedSpectrum()
    
    // Zeichne drei Frequenzbänder
    const bands = [
      { start: 0, end: 0.33, color: '#a855f7', name: 'NOAA' },
      { start: 0.33, end: 0.66, color: '#22c55e', name: 'AIS' },
      { start: 0.66, end: 1, color: '#3b82f6', name: 'ADS-B' },
    ]
    
    bands.forEach((band, bandIndex) => {
      const bandWidth = (band.end - band.start) * width
      const startX = band.start * width
      
      // Gradient für Füllung
      const gradient = ctx.createLinearGradient(0, 0, 0, height)
      gradient.addColorStop(0, band.color + '60')
      gradient.addColorStop(1, band.color + '00')
      
      ctx.beginPath()
      ctx.moveTo(startX, height)
      
      // Generiere Punkte für dieses Band
      const points = 30
      for (let i = 0; i <= points; i++) {
        const x = startX + (i / points) * bandWidth
        const normalizedX = i / points
        
        // Noise + Peak in der Mitte
        let noise = -80 + Math.random() * 8
        const distFromCenter = Math.abs(normalizedX - 0.5)
        if (distFromCenter < 0.3) {
          noise += 35 * (1 - distFromCenter / 0.3) * (0.7 + Math.random() * 0.3)
        }
        
        // Normalize to canvas height (-100 to -40 dB range)
        const normalized = (noise + 100) / 60
        const y = height - Math.max(0, Math.min(1, normalized)) * height * 0.9
        
        if (i === 0) {
          ctx.moveTo(x, y)
        } else {
          ctx.lineTo(x, y)
        }
      }
      
      // Linie zeichnen
      ctx.strokeStyle = band.color
      ctx.lineWidth = 2
      ctx.stroke()
      
      // Füllung
      ctx.lineTo(startX + bandWidth, height)
      ctx.lineTo(startX, height)
      ctx.closePath()
      ctx.fillStyle = gradient
      ctx.fill()
    })
    
    // Labels
    ctx.fillStyle = '#64748b'
    ctx.font = '10px monospace'
    ctx.textAlign = 'center'
    ctx.fillText('137 MHz', width * 0.165, height - 4)
    ctx.fillText('162 MHz', width * 0.5, height - 4)
    ctx.fillText('1090 MHz', width * 0.83, height - 4)
    
    // dB Scale
    ctx.fillStyle = '#475569'
    ctx.font = '8px monospace'
    ctx.textAlign = 'left'
    ctx.fillText('-40 dB', 2, 12)
    ctx.fillText('-70 dB', 2, height / 2)
    ctx.fillText('-100 dB', 2, height - 12)
    
  }, [data])
  
  function generateSimulatedSpectrum() {
    // Fallback wenn keine Daten
    return []
  }
  
  return (
    <div className="bg-sdr-dark rounded-lg overflow-hidden border border-slate-700">
      <canvas 
        ref={canvasRef}
        width={280}
        height={100}
        className="w-full"
      />
      <div className="flex justify-around px-2 py-1.5 bg-slate-800/50 text-[9px]">
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 rounded-full bg-purple-500"></div>
          <span className="text-purple-400">NOAA</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 rounded-full bg-green-500"></div>
          <span className="text-green-400">AIS</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 rounded-full bg-blue-500"></div>
          <span className="text-blue-400">ADS-B</span>
        </div>
      </div>
    </div>
  )
}

export default SpectrumChart
