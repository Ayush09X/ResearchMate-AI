import { useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, CheckCircle2, FileUp, Loader2 } from 'lucide-react';
import { api } from '../services/api';

export default function UploadPage() {
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [results, setResults] = useState([]);

  const handleFileChange = (e) => {
    const selected = Array.from(e.target.files || []);
    setFiles(selected);
    setResults([]);
  };

  const handleUpload = async () => {
    if (!files.length) return;
    setUploading(true);
    const outcome = [];

    for (const file of files) {
      try {
        const meta = await api.uploadDocument(file);
        outcome.push({ name: file.name, ok: true, meta });
      } catch (err) {
        outcome.push({ name: file.name, ok: false, error: err.message });
      }
    }

    setResults(outcome);
    setUploading(false);
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Upload Research Papers
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          Upload one or more academic PDFs. ResearchMate AI extracts page-numbered text,
          rejects scanned/empty PDFs, chunks content, and indexes embeddings in FAISS.
        </p>
      </div>

      <div className="rounded-xl border-2 border-dashed border-slate-300 bg-white p-8 text-center space-y-4">
        <div className="mx-auto h-12 w-12 rounded-full bg-blue-50 text-blue-800 flex items-center justify-center">
          <FileUp className="h-6 w-6" />
        </div>
        <div>
          <label className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-900 cursor-pointer">
            <span>Select PDF File(s)</span>
            <input
              type="file"
              accept=".pdf,application/pdf"
              multiple
              onChange={handleFileChange}
              className="hidden"
            />
          </label>
          <p className="mt-2 text-xs text-slate-500">
            Only text-extractable .pdf files up to 20 MB each.
          </p>
        </div>

        {files.length > 0 && (
          <div className="pt-4 border-t border-slate-200 text-left space-y-2">
            <div className="text-xs font-medium text-slate-500 uppercase">
              Selected ({files.length})
            </div>
            <ul className="space-y-1 text-sm text-slate-700">
              {files.map((f) => (
                <li key={f.name} className="flex justify-between font-mono text-xs">
                  <span>{f.name}</span>
                  <span className="text-slate-500">
                    {(f.size / (1024 * 1024)).toFixed(2)} MB
                  </span>
                </li>
              ))}
            </ul>
            <button
              type="button"
              disabled={uploading}
              onClick={handleUpload}
              className="mt-3 inline-flex items-center gap-2 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50 cursor-pointer"
            >
              {uploading && <Loader2 className="h-4 w-4 animate-spin" />}
              {uploading ? 'Processing & Indexing...' : 'Process & Index PDFs'}
            </button>
          </div>
        )}
      </div>

      {results.length > 0 && (
        <div className="space-y-3">
          <h2 className="text-sm font-semibold text-slate-800">Upload Results</h2>
          {results.map((item) =>
            item.ok ? (
              <div
                key={item.name}
                className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 flex flex-wrap items-center justify-between gap-3"
              >
                <div className="flex items-start gap-2.5">
                  <CheckCircle2 className="h-5 w-5 text-emerald-700 shrink-0 mt-0.5" />
                  <div>
                    <div className="text-sm font-semibold text-emerald-950">
                      {item.meta.title}
                    </div>
                    <div className="text-xs text-emerald-800 mt-0.5">
                      {item.meta.page_count} pages · {item.meta.chunk_count} chunks ·{' '}
                      {item.meta.processing_time_ms} ms
                    </div>
                  </div>
                </div>
                <Link
                  to={`/reader/${item.meta.doc_id}`}
                  className="rounded-lg bg-emerald-800 px-3 py-1.5 text-xs font-medium text-white hover:bg-emerald-900"
                >
                  Open in Reader
                </Link>
              </div>
            ) : (
              <div
                key={item.name}
                className="rounded-xl border border-red-200 bg-red-50 p-4 flex items-start gap-2.5"
              >
                <AlertCircle className="h-5 w-5 text-red-700 shrink-0 mt-0.5" />
                <div>
                  <div className="text-sm font-semibold text-red-950">{item.name}</div>
                  <div className="text-xs text-red-800 mt-0.5">{item.error}</div>
                </div>
              </div>
            )
          )}
        </div>
      )}
    </div>
  );
}
