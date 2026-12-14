import Answer from '../components/Answer';
import { useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import {
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  Loader2,
  Search,
} from 'lucide-react';
import CitationBadge from '../components/CitationBadge';
import { api } from '../services/api';

export default function ReaderPage() {
  const { docId } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  const [docs, setDocs] = useState([]);
  const [selectedDocId, setSelectedDocId] = useState(docId || '');
  const [doc, setDoc] = useState(null);
  const [currentPage, setCurrentPage] = useState(
    Number(searchParams.get('page')) || 1
  );
  const [activeTab, setActiveTab] = useState('ask');
  const [loadingDoc, setLoadingDoc] = useState(false);
  const [error, setError] = useState('');

  // Ask tab state
  const [question, setQuestion] = useState('');
  const [retrievalMode, setRetrievalMode] = useState('hybrid');
  const [qaResult, setQaResult] = useState(null);
  const [qaLoading, setQaLoading] = useState(false);

  // Summary tab state
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);

  // Insights tab state
  const [insights, setInsights] = useState(null);
  const [insightsLoading, setInsightsLoading] = useState(false);

  // Terminology tab state
  const [term, setTerm] = useState('');
  const [termResult, setTermResult] = useState(null);
  const [termLoading, setTermLoading] = useState(false);

  useEffect(() => {
    api.listDocuments().then((res) => {
      const list = res.documents || [];
      setDocs(list);
      if (!selectedDocId && list.length > 0) {
        setSelectedDocId(list[0].doc_id);
      }
    });
  }, []);

  useEffect(() => {
    if (docId) setSelectedDocId(docId);
  }, [docId]);

  useEffect(() => {
    const p = Number(searchParams.get('page'));
    if (p && p >= 1) setCurrentPage(p);
  }, [searchParams]);

  useEffect(() => {
    if (!selectedDocId) return;
    setLoadingDoc(true);
    setError('');
    setTermResult(null);
    setSummary(null);
    setInsights(null);
    setQaResult(null);
    api
      .getDocument(selectedDocId)
      .then((data) => {
        setDoc(data);
        setCurrentPage((prev) =>
          prev >= 1 && prev <= data.page_count ? prev : 1
        );
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoadingDoc(false));
  }, [selectedDocId]);

  const jumpToPage = (pageNum) => {
    if (!doc) return;
    const bounded = Math.max(1, Math.min(doc.page_count, pageNum));
    setCurrentPage(bounded);
    setSearchParams({ page: String(bounded) });
  };

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!question.trim() || !selectedDocId) return;
    setQaLoading(true);
    try {
      const res = await api.queryRag({
        question,
        doc_ids: [selectedDocId],
        retrieval_mode: retrievalMode,
      });
      setQaResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setQaLoading(false);
    }
  };

  const handleLoadSummary = async () => {
    if (!selectedDocId) return;
    setSummaryLoading(true);
    try {
      const res = await api.summarizeDocument(selectedDocId);
      setSummary(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setSummaryLoading(false);
    }
  };

  const handleLoadInsights = async () => {
    if (!selectedDocId) return;
    setInsightsLoading(true);
    try {
      const res = await api.extractInsights(selectedDocId);
      setInsights(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setInsightsLoading(false);
    }
  };

  const handleExplainTerm = async (e) => {
    e.preventDefault();
    if (!term.trim() || !selectedDocId) return;
    setTermLoading(true);
    try {
      const res = await api.explainTerm({ term, doc_id: selectedDocId });
      setTermResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setTermLoading(false);
    }
  };

  if (docs.length === 0 && !loadingDoc) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-10 text-center space-y-3">
        <h2 className="text-lg font-semibold text-slate-900">No Documents Available</h2>
        <p className="text-sm text-slate-600">
          Upload an academic PDF first to inspect pages and run grounded analysis.
        </p>
        <Link
          to="/upload"
          className="inline-flex rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900"
        >
          Go to Upload
        </Link>
      </div>
    );
  }

  const pageObj = doc?.pages_preview?.find((p) => p.page_number === currentPage);

  return (
    <div className="space-y-4">
      {/* Header bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <select
            value={selectedDocId}
            onChange={(e) => setSelectedDocId(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-800 max-w-md"
          >
            {docs.map((d) => (
              <option key={d.doc_id} value={d.doc_id}>
                {d.title} ({d.page_count}p)
              </option>
            ))}
          </select>
          {doc && (
            <a
              href={api.getPdfFileUrl(doc.doc_id)}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              Open Raw PDF <ExternalLink className="h-3.5 w-3.5" />
            </a>
          )}
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-800">
          {error}
        </div>
      )}

      {/* Split Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Page-by-page document viewer */}
        <div className="lg:col-span-6 rounded-xl border border-slate-200 bg-white flex flex-col h-[76vh]">
          <div className="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Extracted Page Text
            </span>
            {doc && (
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => jumpToPage(currentPage - 1)}
                  disabled={currentPage <= 1}
                  className="rounded border border-slate-200 p-1 hover:bg-slate-100 disabled:opacity-40 cursor-pointer"
                >
                  <ChevronLeft className="h-4 w-4" />
                </button>
                <span className="text-xs font-mono text-slate-700">
                  Page {currentPage} / {doc.page_count}
                </span>
                <button
                  type="button"
                  onClick={() => jumpToPage(currentPage + 1)}
                  disabled={currentPage >= doc.page_count}
                  className="rounded border border-slate-200 p-1 hover:bg-slate-100 disabled:opacity-40 cursor-pointer"
                >
                  <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            )}
          </div>
          <div className="p-5 overflow-y-auto flex-1 text-sm leading-relaxed text-slate-800 whitespace-pre-wrap">
            {loadingDoc ? (
              <div className="text-slate-500">Loading document...</div>
            ) : pageObj ? (
              pageObj.text
            ) : (
              <div className="text-slate-500">No text on this page.</div>
            )}
          </div>
        </div>

        {/* Right: Intelligence & Citations */}
        <div className="lg:col-span-6 rounded-xl border border-slate-200 bg-white flex flex-col h-[76vh]">
          <div className="px-4 pt-3 border-b border-slate-200 flex gap-4 text-sm font-medium">
            {[
              { id: 'ask', label: 'Ask Paper' },
              { id: 'summary', label: 'Summary' },
              { id: 'insights', label: 'Insights' },
              { id: 'terms', label: 'Terminology' },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`pb-3 border-b-2 transition-colors cursor-pointer ${
                  activeTab === tab.id
                    ? 'border-blue-800 text-blue-800'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          <div className="p-5 overflow-y-auto flex-1 space-y-4">
            {activeTab === 'ask' && (
              <>
                <form onSubmit={handleAsk} className="space-y-3">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={question}
                      onChange={(e) => setQuestion(e.target.value)}
                      placeholder="Ask a question grounded in this paper..."
                      className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:border-blue-700"
                    />
                    <select
                      value={retrievalMode}
                      onChange={(e) => setRetrievalMode(e.target.value)}
                      className="rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-700"
                    >
                      <option value="hybrid">Hybrid</option>
                      <option value="dense">Dense</option>
                      <option value="bm25">BM25</option>
                      <option value="hybrid_rerank">Hybrid + Rerank</option>
                    </select>
                  </div>
                  <button
                    type="submit"
                    disabled={qaLoading}
                    className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 disabled:opacity-50 cursor-pointer"
                  >
                    {qaLoading ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Search className="h-4 w-4" />
                    )}
                    Retrieve & Answer
                  </button>
                </form>

                {qaResult && (
                  <div className="space-y-3 pt-2">
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-800 whitespace-pre-wrap leading-relaxed">
                      <Answer>{qaResult.answer}</Answer>
                    </div>
                    <div className="text-xs text-slate-500 flex gap-4">
                      <span>Mode: {qaResult.retrieval_mode}</span>
                      <span>Retrieval: {qaResult.retrieval_latency_ms} ms</span>
                      {qaResult.insufficient_evidence && (
                        <span className="text-amber-700 font-medium">
                          Insufficient evidence flagged
                        </span>
                      )}
                    </div>
                    {qaResult.citations?.length > 0 && (
                      <div className="space-y-2">
                        <div className="text-xs font-semibold uppercase text-slate-500">
                          Supporting Citations (click to jump to page)
                        </div>
                        <div className="flex flex-wrap gap-2">
                          {qaResult.citations.filter((c,i,all) => all.findIndex(x => x.doc_id === c.doc_id && x.page_number === c.page_number) === i).map((c) => (
                            <CitationBadge
                              key={c.chunk_id}
                              citation={c}
                              onNavigatePage={(p) => jumpToPage(p)}
                            />
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </>
            )}

            {activeTab === 'summary' && (
              <div className="space-y-4">
                <button
                  type="button"
                  onClick={handleLoadSummary}
                  disabled={summaryLoading}
                  className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 disabled:opacity-50 cursor-pointer"
                >
                  {summaryLoading && <Loader2 className="h-4 w-4 animate-spin" />}
                  Generate 9-Point Structured Summary
                </button>
                {summary && (
                  <div className="space-y-3">
                    {summary.sections.map((sec) => (
                      <div
                        key={sec.section}
                        className="rounded-lg border border-slate-200 p-3.5 space-y-1.5"
                      >
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-semibold text-slate-900">
                            {sec.section}
                          </h3>
                          <div className="text-xs leading-6">
                            {sec.supporting_pages.map((p, index) => (
                              <button
                                key={p}
                                type="button"
                                onClick={() => jumpToPage(p)}
                                className="inline whitespace-nowrap rounded bg-blue-50 px-1.5 py-0.5 text-[11px] font-mono text-blue-800 hover:bg-blue-100 cursor-pointer"
                              >
                                {index ? ', ' : ''}Page {p}
                              </button>
                            ))}
                          </div>
                        </div>
                        <Answer embedded>{sec.content}</Answer>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === 'insights' && (
              <div className="space-y-4">
                <button
                  type="button"
                  onClick={handleLoadInsights}
                  disabled={insightsLoading}
                  className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 disabled:opacity-50 cursor-pointer"
                >
                  {insightsLoading && <Loader2 className="h-4 w-4 animate-spin" />}
                  Extract Grounded Research Insights
                </button>
                {insights && (
                  <div className="space-y-3 text-xs">
                    {[
                      ['Important Findings', insights.important_findings],
                      ['Algorithms & Models', insights.algorithms],
                      ['Datasets', insights.datasets],
                      ['Evaluation Metrics', insights.evaluation_metrics],
                      ['Limitations', insights.limitations],
                      ['Research Gaps', insights.research_gaps],
                    ].map(([label, items]) => (
                      <div key={label} className="rounded-lg border border-slate-200 p-3.5">
                        <div className="font-semibold text-slate-900 mb-1.5">{label}</div>
                        <ul className="list-disc pl-4 space-y-1 text-slate-700">
                          {items.map((item, idx) => (
                            <li key={idx}><Answer embedded>{item}</Answer></li>
                          ))}
                        </ul>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === 'terms' && (
              <div className="space-y-4">
                <form onSubmit={handleExplainTerm} className="flex gap-2">
                  <input
                    type="text"
                    value={term}
                    onChange={(e) => setTerm(e.target.value)}
                    placeholder="Enter technical term (e.g., Reciprocal Rank Fusion, DP-SGD)..."
                    className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                  <button
                    type="submit"
                    disabled={termLoading}
                    className="rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 disabled:opacity-50 cursor-pointer"
                  >
                    {termLoading ? 'Explaining...' : 'Explain'}
                  </button>
                </form>
                {termResult && (
                  <div className="rounded-lg border border-slate-200 p-4 space-y-2.5 text-sm">
                    <div className="font-semibold text-slate-900">{termResult.term}</div>
                    {!termResult.citations?.length ? <Answer embedded>{termResult.simple_explanation}</Answer> : <>
                    <div>
                      <span className="text-xs font-semibold text-slate-500 uppercase">Simple: </span>
                      <Answer embedded>{termResult.simple_explanation}</Answer>
                    </div>
                    <div>
                      <span className="text-xs font-semibold text-slate-500 uppercase">Technical: </span>
                      <Answer embedded>{termResult.technical_explanation}</Answer>
                    </div>
                    <div>
                      <span className="text-xs font-semibold text-slate-500 uppercase">Example: </span>
                      <Answer embedded>{termResult.example}</Answer>
                    </div>
                    <div>
                      <span className="text-xs font-semibold text-slate-500 uppercase">Paper Context: </span>
                      <Answer embedded>{termResult.paper_context}</Answer>
                    </div>
                    </>}
                    {termResult.citations?.length > 0 && (
                      <div className="flex flex-wrap gap-2 pt-1">
                        {termResult.citations.filter((c,i,all) => all.findIndex(x => x.doc_id === c.doc_id && x.page_number === c.page_number) === i).map((c) => (
                          <CitationBadge
                            key={c.chunk_id}
                            citation={c}
                            onNavigatePage={(p) => jumpToPage(p)}
                          />
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
