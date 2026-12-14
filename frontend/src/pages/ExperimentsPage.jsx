import { useEffect, useState } from 'react';
import { FlaskConical } from 'lucide-react';
import { api } from '../services/api';

export default function ExperimentsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .getExperimentResults()
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          ML Experiment Results Dashboard
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          Reproducible benchmarks recorded in <code className="font-mono">evaluation/results/</code>.
          Only actually measured runs are displayed.
        </p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-800">
          {error}
        </div>
      )}

      {loading ? (
        <div className="p-8 text-sm text-slate-500">Loading benchmark results...</div>
      ) : !data || data.experiments.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-8 text-center space-y-2">
          <FlaskConical className="h-8 w-8 text-slate-400 mx-auto" />
          <div className="font-semibold text-slate-900">Experiments Pending</div>
          <p className="text-sm text-slate-600 max-w-lg mx-auto">
            No experiment result JSON files were found yet. Run{' '}
            <code className="font-mono text-xs bg-slate-100 px-1.5 py-0.5 rounded">
              python evaluation/experiments/run_experiments.py
            </code>{' '}
            to generate measured results.
          </p>
        </div>
      ) : (
        <>
          {data.dataset_info?.loaded && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 flex flex-wrap gap-6 text-sm">
              <div>
                <span className="text-slate-500">Dataset:</span>{' '}
                <span className="font-semibold">{data.dataset_info.name}</span>
              </div>
              <div>
                <span className="text-slate-500">Papers:</span>{' '}
                <span className="font-semibold">{data.dataset_info.num_papers}</span>
              </div>
              <div>
                <span className="text-slate-500">Questions:</span>{' '}
                <span className="font-semibold">{data.dataset_info.num_questions}</span>
              </div>
            </div>
          )}

          <div className="space-y-6">
            {data.experiments.map((exp) => {
              const rows = exp.results || [];
              const columns = rows.length > 0 ? Object.keys(rows[0]) : [];
              return (
                <div
                  key={exp.experiment_id}
                  className="rounded-xl border border-slate-200 bg-white overflow-hidden"
                >
                  <div className="px-6 py-4 border-b border-slate-200">
                    <h2 className="font-semibold text-slate-900">{exp.title}</h2>
                    {exp.config && (
                      <div className="text-xs font-mono text-slate-500 mt-1">
                        {JSON.stringify(exp.config)}
                      </div>
                    )}
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
                        <tr>
                          {columns.map((col) => (
                            <th key={col} className="px-4 py-3 font-semibold">
                              {col.replaceAll('_', ' ')}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {rows.map((row, idx) => (
                          <tr key={idx} className="hover:bg-slate-50/70">
                            {columns.map((col) => (
                              <td key={col} className="px-4 py-3 font-mono text-slate-800">
                                {String(row[col])}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
