import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  FlaskConical,
  GitCompare,
  GraduationCap,
  SearchCheck,
  ShieldCheck,
} from 'lucide-react';

const CAPABILITIES = [
  {
    icon: SearchCheck,
    title: 'Hybrid FAISS + BM25 Retrieval',
    desc: 'Combines dense semantic embeddings with BM25 keyword matching via Reciprocal Rank Fusion and optional cross-encoder reranking.',
  },
  {
    icon: BookOpen,
    title: 'Page-Level Source Citations',
    desc: 'Every extracted chunk preserves its exact PDF page number so you can jump directly to supporting evidence.',
  },
  {
    icon: GitCompare,
    title: 'Multi-Paper Comparison',
    desc: 'Compare objectives, datasets, algorithms, metrics, results, and limitations side by side across uploaded papers.',
  },
  {
    icon: FlaskConical,
    title: 'Reproducible ML Benchmarks',
    desc: 'Built-in evaluation suite measuring Precision@K, Recall@K, MRR, chunk-size trade-offs, and retrieval latency.',
  },
  {
    icon: ShieldCheck,
    title: 'Honest Grounding & Safety',
    desc: 'Refuses unanswerable questions when evidence is missing and treats uploaded PDF text as untrusted data.',
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#FAF9F6] text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-blue-800 text-white flex items-center justify-center">
              <GraduationCap className="h-5 w-5" />
            </div>
            <span className="font-semibold text-base tracking-tight">ResearchMate AI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              to="/experiments"
              className="text-sm font-medium text-slate-600 hover:text-slate-900 px-3 py-2"
            >
              Benchmarks
            </Link>
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-1.5 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 transition-colors"
            >
              Open Workspace <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </header>

      <section className="max-w-6xl mx-auto px-6 py-16 lg:py-24">
        <div className="max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-xs font-medium text-blue-800 mb-6">
            Applied AI / NLP Research Intelligence Platform
          </div>
          <h1 className="text-4xl lg:text-5xl font-bold tracking-tight text-slate-900 leading-tight">
            Understand Research. Discover Knowledge.
          </h1>
          <p className="mt-5 text-lg text-slate-600 leading-relaxed">
            Upload academic PDFs, inspect page-grounded answers with citations, compare
            methodologies across papers, and evaluate retrieval pipelines with reproducible
            IR metrics.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-5 py-3 text-sm font-medium text-white hover:bg-blue-900 transition-colors"
            >
              Upload Research Papers <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-5 py-3 text-sm font-medium text-slate-800 hover:bg-slate-50 transition-colors"
            >
              Go to Dashboard
            </Link>
          </div>
        </div>

        <div className="mt-16 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {CAPABILITIES.map(({ icon: Icon, title, desc }) => (
            <div
              key={title}
              className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs"
            >
              <div className="h-10 w-10 rounded-lg bg-blue-50 text-blue-800 flex items-center justify-center mb-4">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="font-semibold text-slate-900">{title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
