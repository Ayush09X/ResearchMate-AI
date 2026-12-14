import { useEffect, useState } from 'react';
import { GitCompare, Loader2 } from 'lucide-react';
import CitationBadge from '../components/CitationBadge';
import { api } from '../services/api';

export default function ComparePage() {
  const [docs, setDocs] = useState([]);
  const [selected, setSelected] = useState([]);
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.listDocuments().then((res) => setDocs(res.documents || []));
  }, []);

  const toggleSelect = (docId) => {
    setSelected((prev) => {
      if (prev.includes(docId)) return prev.filter((id) => id !== docId);
      if (prev.length >= 4) return prev;
      return [...prev, docId];
    });
  };

  const handleCompare = async () => {
    if (selected.length < 2) return;
    setLoading(true);
    setError('');
    try {
      const res = await api.comparePapers(selected);
      setComparison(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Paper Comparison Workspace
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          Select 2 to 4 uploaded papers to compare objectives, methodologies, datasets,
          metrics, results, limitations, and gaps with supporting citations.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-4">
        <div className="text-xs font-semibold uppercase text-slate-500">
          Select Papers ({selected.length}/4)
        </div>
        {docs.length < 2 ? (
          <p className="text-sm text-slate-500">
            Upload at least 2 papers to run a side-by-side comparison.
          </p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {docs.map((d) => {
              const active = selected.includes(d.doc_id);
              return (
                <button
                  key={d.doc_id}
                  type="button"
                  onClick={() => toggleSelect(d.doc_id)}
                  className={`rounded-lg border px-3 py-2 text-xs font-medium cursor-pointer transition-colors ${
                    active
                      ? 'border-blue-700 bg-blue-50 text-blue-900'
                      : 'border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100'
                  }`}
                >
                  {d.filename}
                </button>
              );
            })}
          </div>
        )}

        <button
          type="button"
          disabled={selected.length < 2 || loading}
          onClick={handleCompare}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 disabled:opacity-50 cursor-pointer"
        >
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <GitCompare className="h-4 w-4" />
          )}
          Compare Selected Papers
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-800">
          {error}
        </div>
      )}

      {comparison && (
        <div className="space-y-4">
          {comparison.dimensions.map((dim) => (
            <div
              key={dim.dimension}
              className="rounded-xl border border-slate-200 bg-white p-5 space-y-3"
            >
              <h3 className="font-semibold text-slate-900">{dim.dimension}</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {comparison.papers.map((paper, idx) => (
                  <div
                    key={paper.doc_id}
                    className="rounded-lg border border-slate-200 bg-slate-50 p-3.5 space-y-1.5"
                  >
                    <div className="text-xs font-semibold text-blue-800">
                      Paper {String.fromCharCode(65 + idx)}: {paper.filename}
                    </div>
                    <p className="text-xs text-slate-700 leading-relaxed">
                      {dim.paper_entries[paper.doc_id]}
                    </p>
                  </div>
                ))}
              </div>
              {dim.citations?.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {dim.citations.map((c) => (
                    <CitationBadge key={`${dim.dimension}-${c.chunk_id}`} citation={c} />
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
