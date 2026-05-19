import React from 'react'
import { Camera } from 'lucide-react'

export default function Header() {
  return (
    <header className="flex items-center gap-4">
      <div className="p-3 bg-slate-800 rounded-md text-accent">
        <Camera size={20} />
      </div>
      <div>
        <h1 className="text-2xl font-semibold tracking-wide">ArtRAG: Multimodal Stylistic Attribution</h1>
        <p className="text-slate-400 mt-1">Analyze artwork with a Vision LLM and find historical stylistic matches.</p>
      </div>
    </header>
  )
}
