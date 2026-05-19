import React from 'react'

export default function Card({ match, placeholder = false }: any) {
  if (placeholder) {
    return (
      <div className="p-4 bg-slate-700 rounded-md h-36 flex flex-col justify-between">
        <div className="h-10 bg-slate-600 rounded mb-2 animate-pulse" />
        <div className="h-6 bg-slate-600 rounded w-3/4 animate-pulse" />
      </div>
    )
  }
  return (
    <div className="p-4 bg-slate-700 rounded-md h-36 flex flex-col justify-between">
      <div className="text-sm font-semibold">{match?.metadata?.title || 'Unknown'}</div>
      <div className="text-xs text-slate-300">{match?.metadata?.artist || match?.metadata?.movement || ''}</div>
      <div className="text-xs text-slate-400">score: {Number(match?.score).toFixed(3)}</div>
    </div>
  )
}
