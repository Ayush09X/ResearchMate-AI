import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BookOpen,
  FileText,
  Layers,
  MessageSquare,
  Trash2,
  Upload,
} from 'lucide-react';
import { api } from '../services/api';

export default function DashboardPage() {
  const [docs, setDocs] = useState([]);
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [docRes, convRes] = await Promise.all([
        api.listDocuments(),
        api.listConversations(),
      ]);
      setDocs(docRes.documents || []);
      setConversations(convRes || []);
    } catch (err) {
      setError(err.message || 'Failed to load dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleDelete = async (docId) => {
    try {
      await api.deleteDocument(docId);
      setDocs((prev) => prev.filter((d) => d.doc_id !== docId));
    } catch (err) {
      setError(err.message);
    }
  };

  const totalPages = docs.reduce((sum, d) => sum + (d.page_count || 0), 0);
  const totalChunks = docs.reduce((sum, d) => sum + (d.chunk_count || 0), 0);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Research Dashboard
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Manage indexed papers, jump into the document reader, or resume research chats.
          </p>
        </div>
        <Link
          to="/upload"
          className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-900 transition-colors"
        >
          <Upload className="h-4 w-4" /> Upload PDF
        </Link>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
          {error}
        </div>
      )}

      {/* Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500 uppercase tracking-wider">
            <FileText className="h-4 w-4 text-blue-700" /> Indexed Papers
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{docs.length}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500 uppercase tracking-wider">
            <BookOpen className="h-4 w-4 text-blue-700" /> Total Pages
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{totalPages}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500 uppercase tracking-wider">
            <Layers className="h-4 w-4 text-blue-700" /> Vector Chunks
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{totalChunks}</div>
        </div>
      </div>

      {/* Papers list */}
      <div className="rounded-xl border border-slate-200 bg-white">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="font-semibold text-slate-900">Uploaded Research Papers</h2>
          <span className="text-xs text-slate-500">{docs.length} document(s)</span>
        </div>

        {loading ? (
          <div className="p-8 text-center text-sm text-slate-500">Loading documents...</div>
        ) : docs.length === 0 ? (
          <div className="p-10 text-center space-y-3">
            <p className="text-sm text-slate-600">
              No research papers uploaded yet. Upload a PDF to extract text, build FAISS
              embeddings, and start asking cited questions.
            </p>
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-800 hover:bg-slate-50"
            >
              <Upload className="h-4 w-4" /> Upload your first PDF
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-slate-200">
            {docs.map((doc) => (
              <div
                key={doc.doc_id}
                className="px-6 py-4 flex flex-wrap items-center justify-between gap-4 hover:bg-slate-50/60"
              >
                <div className="min-w-0 flex-1">
                  <Link
                    to={`/reader/${doc.doc_id}`}
                    className="font-medium text-slate-900 hover:text-blue-800 truncate block"
                  >
                    {doc.title}
                  </Link>
                  <div className="mt-1 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                    <span className="font-mono">{doc.filename}</span>
                    <span>{doc.page_count} pages</span>
                    <span>{doc.chunk_count} chunks</span>
                    <span>{doc.processing_time_ms} ms parse</span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Link
                    to={`/reader/${doc.doc_id}`}
                    className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
                  >
                    Open Reader
                  </Link>
                  <button
                    type="button"
                    onClick={() => handleDelete(doc.doc_id)}
                    className="rounded-lg border border-slate-200 p-1.5 text-slate-500 hover:border-red-200 hover:bg-red-50 hover:text-red-700 cursor-pointer"
                    title="Delete paper"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent conversations */}
      <div className="rounded-xl border border-slate-200 bg-white">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="font-semibold text-slate-900">Recent Research Conversations</h2>
          <Link to="/chat" className="text-xs font-medium text-blue-800 hover:underline">
            New Chat
          </Link>
        </div>
        {conversations.length === 0 ? (
          <div className="p-6 text-sm text-slate-500">
            No conversations yet. Start a grounded research chat after uploading a paper.
          </div>
        ) : (
          <div className="divide-y divide-slate-200">
            {conversations.slice(0, 5).map((conv) => (
              <Link
                key={conv.conversation_id}
                to={`/chat?id=${conv.conversation_id}`}
                className="px-6 py-3.5 flex items-center justify-between hover:bg-slate-50"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <MessageSquare className="h-4 w-4 text-blue-700 shrink-0" />
                  <span className="text-sm font-medium text-slate-800 truncate">
                    {conv.title}
                  </span>
                </div>
                <span className="text-xs text-slate-500 shrink-0">
                  {conv.message_count} messages
                </span>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
