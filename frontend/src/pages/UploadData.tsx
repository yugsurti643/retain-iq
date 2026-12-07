import { ChangeEvent, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

const API_URL = 'http://localhost:8000';

export default function UploadData() {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');
  const [uploading, setUploading] = useState(false);

  const handleFile = (event: ChangeEvent<HTMLInputElement>) => {
    setFile(event.target.files?.[0] ?? null);
    setStatus('');
    setError('');
  };

  const upload = async () => {
    if (!file) {
      setError('Choose a CSV file first.');
      return;
    }

    setUploading(true);
    setError('');
    setStatus('');

    try {
      const formData = new FormData();
      formData.append('file', file);
      const response = await fetch(`${API_URL}/api/customers/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` },
        body: formData,
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || 'Upload failed');
      setStatus(`${result.imported} customer records imported successfully.`);
      setTimeout(() => navigate('/app/customers'), 700);
    } catch (uploadError) {
      setError(uploadError instanceof Error ? uploadError.message : 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="max-w-3xl">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="eyebrow">Data intake</p>
          <h1 className="display-title mt-3 text-3xl text-white">Upload customer data</h1>
          <p className="mt-2 text-slate-400">Import a CSV and RetainIQ will score every customer using the churn model.</p>
        </div>
      </div>

      <div className="mt-8 rounded-[2rem] border border-white/10 bg-[linear-gradient(135deg,rgba(10,17,24,0.94),rgba(11,18,24,0.88))] p-8 shadow-[0_12px_24px_rgba(2,6,23,0.18)]">
        <label className="flex min-h-52 cursor-pointer flex-col items-center justify-center rounded-[1.5rem] border border-dashed border-cyan-400/30 bg-cyan-400/[0.03] px-6 text-center transition hover:border-cyan-300 hover:bg-cyan-400/[0.05]">
          <input type="file" accept=".csv,text/csv" onChange={handleFile} className="sr-only" />
          <span className="text-lg font-semibold text-white">{file ? file.name : 'Choose a CSV file'}</span>
          <span className="mt-2 text-sm text-slate-400">Required columns: tenure, monthly_charges, total_charges, contract</span>
        </label>

        {error && <p className="mt-4 rounded-2xl border border-red-500/40 bg-red-500/10 p-4 text-red-300">{error}</p>}
        {status && <p className="mt-4 rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-emerald-300">{status}</p>}

        <div className="mt-6 flex flex-wrap gap-3">
          <button onClick={upload} disabled={uploading} className="rounded-2xl bg-cyan-300 px-5 py-3 font-semibold text-slate-950 shadow-[0_0_25px_rgba(103,232,249,0.3)] transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-50">
            {uploading ? 'Analyzing...' : 'Analyze CSV'}
          </button>
          <Link to="/app" className="rounded-2xl border border-white/10 bg-white/[0.02] px-5 py-3 text-slate-300 transition hover:border-cyan-400/30 hover:text-white">Cancel</Link>
        </div>
      </div>
    </div>
  );
}
