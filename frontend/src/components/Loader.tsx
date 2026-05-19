import React from 'react'

export default function Loader({ text = 'Extracting stylistic features...' }: { text?: string }) {
  return (
    <div className="flex items-center gap-4 py-6">
      <div className="w-12 h-12 rounded-full bg-slate-700 animate-pulse" />
      <div>
        <div className="text-slate-400">{text}</div>
      </div>
    </div>
  )
}
