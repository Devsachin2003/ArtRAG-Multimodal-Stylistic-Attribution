const analyzeBtn = document.getElementById('analyzeBtn');
const ingestBtn = document.getElementById('ingestBtn');
const fileInput = document.getElementById('fileInput');
const status = document.getElementById('status');
const output = document.getElementById('output');

const API_BASE = 'http://127.0.0.1:8000/api/v1';

analyzeBtn.addEventListener('click', async () => {
  const file = fileInput.files[0];
  if (!file) {
    status.textContent = 'Choose an image first.';
    return;
  }
  status.textContent = 'Uploading...';
  const fd = new FormData();
  fd.append('file', file);
  try {
    const res = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      body: fd,
    });
    if (!res.ok) {
      const text = await res.text();
      status.textContent = `Error: ${res.status}`;
      output.textContent = text;
      return;
    }
    const data = await res.json();
    status.textContent = 'Analysis complete.';
    output.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    status.textContent = 'Request failed';
    output.textContent = String(err);
  }
});

ingestBtn.addEventListener('click', async () => {
  status.textContent = 'Ingesting...';
  try {
    const res = await fetch(`${API_BASE}/ingest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reset_collection: false }),
    });
    const data = await res.json();
    status.textContent = 'Ingest completed.';
    output.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    status.textContent = 'Ingest failed';
    output.textContent = String(err);
  }
});