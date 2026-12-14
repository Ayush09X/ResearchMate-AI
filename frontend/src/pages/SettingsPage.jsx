import { useEffect, useState } from 'react';
import { CheckCircle2, Save } from 'lucide-react';
import { api } from '../services/api';

export default function SettingsPage() {
  const [form, setForm] = useState(null);
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .getSettings()
      .then(setForm)
      .catch((err) => setError(err.message));
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaved(false);
    setError('');
    try {
      const payload = {
        embedding_model: form.embedding_model,
        chunk_size_tokens: Number(form.chunk_size_tokens),
        chunk_overlap_tokens: Number(form.chunk_overlap_tokens),
        default_top_k: Number(form.default_top_k),
        enable_reranker: Boolean(form.enable_reranker),
        llm_provider: form.llm_provider,
        openai_base_url: form.openai_base_url,
        openai_model: form.openai_model,
        gemini_model: form.gemini_model,
        hf_model: form.hf_model,
      };
      if (apiKeyInput.trim()) {
        if (form.llm_provider === 'openai_compatible') payload.openai_api_key = apiKeyInput.trim();
        if (form.llm_provider === 'gemini') payload.gemini_api_key = apiKeyInput.trim();
        if (form.llm_provider === 'huggingface') payload.hf_api_token = apiKeyInput.trim();
      }
      const updated = await api.updateSettings(payload);
      setForm(updated);
      setApiKeyInput('');
      setSaved(true);
    } catch (err) {
      setError(err.message);
    }
  };

  if (!form) {
    return <div className="text-sm text-slate-500">Loading settings...</div>;
  }

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Settings</h1>
        <p className="text-sm text-slate-600 mt-1">
          Configure embedding models, chunking parameters, and optional LLM providers.
          API keys are kept in memory or environment variables and never returned to the browser.
        </p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-800">
          {error}
        </div>
      )}

      {saved && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-sm text-emerald-800 flex items-center gap-2">
          <CheckCircle2 className="h-4 w-4" /> Runtime settings updated.
        </div>
      )}

      <form onSubmit={handleSave} className="rounded-xl border border-slate-200 bg-white p-6 space-y-5">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Embedding Model
            </label>
            <select
              value={form.embedding_model}
              onChange={(e) => setForm({ ...form, embedding_model: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="all-MiniLM-L6-v2">all-MiniLM-L6-v2 (Fast CPU)</option>
              <option value="BAAI/bge-small-en-v1.5">BAAI/bge-small-en-v1.5</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Default Top-K
            </label>
            <input
              type="number"
              min={1}
              max={20}
              value={form.default_top_k}
              onChange={(e) => setForm({ ...form, default_top_k: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Chunk Size (Tokens)
            </label>
            <input
              type="number"
              min={128}
              max={2048}
              value={form.chunk_size_tokens}
              onChange={(e) => setForm({ ...form, chunk_size_tokens: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Chunk Overlap (Tokens)
            </label>
            <input
              type="number"
              min={0}
              max={512}
              value={form.chunk_overlap_tokens}
              onChange={(e) => setForm({ ...form, chunk_overlap_tokens: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <hr className="border-slate-200" />

        <div className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              LLM Provider ({form.llm_configured ? 'Configured' : 'Retrieval-only mode'})
            </label>
            <select
              value={form.llm_provider}
              onChange={(e) => setForm({ ...form, llm_provider: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="none">None (Retrieval & Extractive Fallback Only)</option>
              <option value="openai_compatible">OpenAI-Compatible (OpenAI / Groq / Ollama)</option>
              <option value="gemini">Google Gemini API</option>
              <option value="huggingface">Hugging Face Inference API</option>
            </select>
          </div>

          {form.llm_provider !== 'none' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {form.llm_provider === 'openai_compatible' && (
                <>
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 mb-1">
                      Base URL
                    </label>
                    <input
                      type="text"
                      value={form.openai_base_url}
                      onChange={(e) => setForm({ ...form, openai_base_url: e.target.value })}
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 mb-1">
                      Model Name
                    </label>
                    <input
                      type="text"
                      value={form.openai_model}
                      onChange={(e) => setForm({ ...form, openai_model: e.target.value })}
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                  </div>
                </>
              )}
              {form.llm_provider === 'gemini' && (
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    Gemini Model
                  </label>
                  <input
                    type="text"
                    value={form.gemini_model}
                    onChange={(e) => setForm({ ...form, gemini_model: e.target.value })}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              )}
              {form.llm_provider === 'huggingface' && (
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    HF Model ID
                  </label>
                  <input
                    type="text"
                    value={form.hf_model}
                    onChange={(e) => setForm({ ...form, hf_model: e.target.value })}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              )}
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">
                  API Key / Token (optional update)
                </label>
                <input
                  type="password"
                  value={apiKeyInput}
                  onChange={(e) => setApiKeyInput(e.target.value)}
                  placeholder="Leave blank to keep existing"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
            </div>
          )}
        </div>

        <button
          type="submit"
          className="inline-flex items-center gap-2 rounded-lg bg-blue-800 px-4 py-2 text-sm font-medium text-white hover:bg-blue-900 cursor-pointer"
        >
          <Save className="h-4 w-4" /> Save Settings
        </button>
      </form>
    </div>
  );
}
