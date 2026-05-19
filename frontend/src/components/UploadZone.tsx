import React, { useCallback, useRef, useState } from 'react'
import { analyzeImage } from '../api'
import { ImageIcon, UploadCloud } from 'lucide-react'

export default function UploadZone({
  onFile,
  onAnalyzeStart,
  onAnalyzeFinish,
  onError,
}: {
  onFile: (f: File) => void
  onAnalyzeStart: () => void
  onAnalyzeFinish: (r: any) => void
  onError: (e: string) => void
}) {
  const inputRef = useRef<HTMLInputElement | null>(null)
  const [preview, setPreview] = useState<string | null>(null)

  const handleFiles = useCallback((file?: File) => {
    if (!file) return
    onFile(file)
    setPreview(URL.createObjectURL(file))
  }, [onFile])

  const handleAnalyze = async () => {
    const fileEl = inputRef.current
    const file = fileEl?.files?.[0]
    if (!file) return onError('No file selected')
    if (file.size > 10 * 1024 * 1024) return onError('File too large (max 10MB)')

    onAnalyzeStart()
    try {
      const res = await analyzeImage(file)
      onAnalyzeFinish(res)
    } catch (err: any) {
      onError(err.message || 'Analyze failed')
    }
  }

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const f = e.dataTransfer.files[0]
      handleFiles(f)
      if (inputRef.current) {
        inputRef.current.files = e.dataTransfer.files
      }
    }
  }

  return (
    <div className="mt-8">
      <label
        onDrop={onDrop}
        onDragOver={(e) => e.preventDefault()}
        className="block border-2 border-dashed border-slate-700 rounded-xl p-6 bg-slate-800 hover:border-slate-600 transition-colors"
      >
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 flex items-center justify-center bg-slate-700 rounded-md">
            <UploadCloud className="text-accent" />
          </div>
          <div>
            <div className="text-lg font-medium">Drag & drop an artwork, or click to select</div>
            <div className="text-slate-500 text-sm">PNG, JPG, JPEG — max 10MB</div>
          </div>
        </div>

        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="sr-only"
          onChange={(e) => {
            const f = e.target.files?.[0]
            if (f) handleFiles(f)
          }}
        />

        {preview && (
          <div className="mt-4">
            <img src={preview} alt="preview" className="max-h-64 rounded-md object-contain border border-slate-700" />
            <div className="mt-3 flex gap-3">
              <button onClick={handleAnalyze} className="px-4 py-2 bg-accent text-black rounded-md font-semibold">Analyze</button>
              <button onClick={() => { setPreview(null); if (inputRef.current) inputRef.current.value = '' }} className="px-4 py-2 border border-slate-700 rounded-md">Remove</button>
            </div>
          </div>
        )}
      </label>
    </div>
  )
}
