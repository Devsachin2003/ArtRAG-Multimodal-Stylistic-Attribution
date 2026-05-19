const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api/v1/analyze'

export async function analyzeImage(file: File) {
  const fd = new FormData()
  fd.append('file', file)
  const res = await fetch(API_BASE, {
    method: 'POST',
    body: fd,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`${res.status} - ${text}`)
  }
  return res.json()
}
