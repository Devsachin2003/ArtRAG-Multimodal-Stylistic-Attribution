import React from 'react'
import Loader from './Loader'
import Card from './Card'

export default function ResultsDashboard({ file, result, loading, error }: any) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div className="md:col-span-1 bg-slate-800 p-4 rounded-lg">
        <h3 className="text-lg font-medium">Uploaded Image</h3>
        <div className="mt-4">
          {file ? (
            <img src={URL.createObjectURL(file)} alt="uploaded" className="w-full rounded-md object-contain border border-slate-700" />
          ) : (
            <div className="text-slate-500">No image uploaded</div>
          )}
        </div>

        <div className="mt-6">
          <h4 className="text-sm font-semibold text-slate-300">Visual Analysis</h4>
          <div className="mt-2 text-sm text-slate-200 whitespace-pre-wrap max-h-64 overflow-auto">
            {loading ? <Loader /> : error ? <div className="text-red-400">{error}</div> : result?.image_description ? result.image_description : <div className="text-slate-500">No analysis yet</div>}
          </div>
        </div>
      </div>

      <div className="md:col-span-2 bg-slate-800 p-4 rounded-lg">
        <h3 className="text-lg font-medium">Historical Context & Similar Works</h3>
        <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-4">
          {loading && <div className="col-span-2 text-slate-400">Searching for similar works...</div>}
          {!loading && result?.matches?.length ? (
            result.matches.map((m: any, i: number) => <Card key={i} match={m} />)
          ) : (
            <>
              <Card placeholder />
              <Card placeholder />
              <Card placeholder />
              <Card placeholder />
            </>
          )}
        </div>
      </div>
    </div>
  )
}
