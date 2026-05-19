import React, { useState } from 'react'
import Header from './components/Header'
import UploadZone from './components/UploadZone'
import ResultsDashboard from './components/ResultsDashboard'

export default function App() {
  const [result, setResult] = useState<any | null>(null)
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 font-sans">
      <div className="max-w-6xl mx-auto px-6 py-10">
        <Header />
        <UploadZone
          onFile={(f) => {
            setFile(f)
            setResult(null)
            setError(null)
          }}
          onAnalyzeStart={() => setLoading(true)}
          onAnalyzeFinish={(r) => {
            setLoading(false)
            setResult(r)
          }}
          onError={(e) => {
            setLoading(false)
            setError(e)
          }}
        />

        <div className="mt-8">
          <ResultsDashboard file={file} result={result} loading={loading} error={error} />
        </div>
      </div>
    </div>
  )
}
