import Answer from '../components/Answer';
import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Loader2, PlusCircle, Send } from 'lucide-react';
import CitationBadge from '../components/CitationBadge';
import { api } from '../services/api';

const SUGGESTED_QUESTIONS = [
  'What problem does this research solve?',
  'Explain the methodology in simple language.',
  'Which dataset was used and what are the main findings?',
  'What are the limitations of this approach?',
];

export default function ChatPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [conversationId, setConversationId] = useState(searchParams.get('id') || null);
  const [history, setHistory] = useState([]);
  const [docs, setDocs] = useState([]);
  const [selectedDocs, setSelectedDocs] = useState([]);
  const [retrievalMode, setRetrievalMode] = useState('hybrid');
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.listDocuments().then((res) => setDocs(res.documents || []));
  }, []);

  useEffect(() => {
    const id = searchParams.get('id');
    setConversationId(id);
    if (id) {
      api
        .getConversation(id)
        .then((msgs) => setHistory(msgs || []))
        .catch(() => setHistory([]));
    } else {
      setHistory([]);
    }
  }, [searchParams]);

  const toggleDoc = (docId) => {
    setSelectedDocs((prev) =>
      prev.includes(docId) ? prev.filter((id) => id !== docId) : [...prev, docId]
    );
  };

  const handleNewChat = () => {
    setConversationId(null);
    setHistory([]);
    setSearchParams({});
  };

  const sendMessage = async (text) => {
    const msg = text.trim();
    if (!msg) return;
    setSending(true);
    setError('');
    try {
      const res = await api.sendChat({
        conversation_id: conversationId,
        message: msg,
        doc_ids: selectedDocs.length > 0 ? selectedDocs : null,
        retrieval_mode: retrievalMode,
      });
      setConversationId(res.conversation_id);
      setHistory(res.history || []);
      setSearchParams({ id: res.conversation_id });
      setInput('');
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            AI Research Chat
          </h1>
          <p className="text-sm text-slate-600">
            Multi-turn conversation grounded in retrieved passages with page citations.
          </p>
        </div>
        <button
          type="button"
          onClick={handleNewChat}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
        >
          <PlusCircle className="h-4 w-4" /> New Conversation
        </button>
      </div>

      {/* Document filter */}
      {docs.length > 0 && (
        <div className="rounded-xl border border-slate-200 bg-white p-3.5 flex flex-wrap items-center gap-2">
          <span className="text-xs font-semibold text-slate-500 uppercase mr-1">
            Scope:
          </span>
          {docs.map((d) => {
            const active = selectedDocs.includes(d.doc_id);
            return (
              <button
                key={d.doc_id}
                type="button"
                onClick={() => toggleDoc(d.doc_id)}
                className={`rounded-md px-2.5 py-1 text-xs font-medium border cursor-pointer ${
                  active
                    ? 'border-blue-700 bg-blue-50 text-blue-800'
                    : 'border-slate-200 bg-slate-50 text-slate-600 hover:bg-slate-100'
                }`}
              >
                {d.filename}
              </button>
            );
          })}
          {selectedDocs.length === 0 && (
            <span className="text-xs text-slate-400">(All uploaded papers)</span>
          )}
        </div>
      )}

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-800">
          {error}
        </div>
      )}

      {/* Chat transcript */}
      <div className="rounded-xl border border-slate-200 bg-white flex flex-col h-[64vh]">
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {history.length === 0 ? (
            <div className="space-y-4 py-6">
              <p className="text-sm text-slate-500 text-center">
                Ask a question about your uploaded papers or try a starter prompt:
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 max-w-2xl mx-auto">
                {SUGGESTED_QUESTIONS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => sendMessage(q)}
                    className="text-left rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs font-medium text-slate-700 hover:border-blue-300 hover:bg-blue-50 cursor-pointer"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            history.map((msg, idx) => (
              <div
                key={idx}
                className={`flex flex-col ${
                  msg.role === 'user' ? 'items-end' : 'items-start'
                }`}
              >
                <div
                  className={`min-w-0 max-w-full md:max-w-3xl rounded-xl px-4 py-3 text-sm whitespace-pre-wrap leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-blue-800 text-white'
                      : 'bg-slate-50 border border-slate-200 text-slate-800'
                  }`}
                >
                  {msg.role === 'user' ? msg.content : <Answer>{msg.content}</Answer>}
                </div>
                {msg.citations?.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1.5 max-w-3xl">
                    {msg.citations.filter((c,i,all) => all.findIndex(x => x.doc_id === c.doc_id && x.page_number === c.page_number) === i).map((c) => (
                      <CitationBadge key={c.chunk_id} citation={c} />
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage(input);
          }}
          className="p-3.5 border-t border-slate-200 flex gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a research question..."
            className="flex-1 rounded-lg border border-slate-300 px-3.5 py-2 text-sm focus:outline-none focus:border-blue-700"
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
          <button
            type="submit"
            disabled={sending}
            className="inline-flex items-center gap-1.5 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 disabled:opacity-50 cursor-pointer"
          >
            {sending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
