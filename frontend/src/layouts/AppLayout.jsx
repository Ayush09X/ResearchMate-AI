import { useEffect, useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  BookOpen,
  FlaskConical,
  GitCompare,
  LayoutDashboard,
  MessageSquare,
  Settings,
  Upload,
  GraduationCap,
} from 'lucide-react';
import { api } from '../services/api';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/upload', label: 'Upload PDFs', icon: Upload },
  { to: '/reader', label: 'Document Reader', icon: BookOpen },
  { to: '/chat', label: 'Research Chat', icon: MessageSquare },
  { to: '/compare', label: 'Compare Papers', icon: GitCompare },
  { to: '/experiments', label: 'Experiments', icon: FlaskConical },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function AppLayout() {
  const [health, setHealth] = useState(null);
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    let mounted = true;
    api
      .health()
      .then((data) => {
        if (mounted) {
          setHealth(data);
          setOffline(false);
        }
      })
      .catch(() => {
        if (mounted) setOffline(true);
      });
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <div className="min-h-screen flex bg-[#FAF9F6] text-slate-900">
      {/* Sidebar */}
      <aside className="w-64 shrink-0 border-r border-slate-200 bg-white flex flex-col">
        <div className="px-5 py-5 border-b border-slate-200">
          <NavLink to="/" className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-blue-800 text-white flex items-center justify-center">
              <GraduationCap className="h-5 w-5" />
            </div>
            <div>
              <div className="font-semibold text-sm tracking-tight text-slate-900">
                ResearchMate AI
              </div>
              <div className="text-[11px] text-slate-500">
                Academic RAG Platform
              </div>
            </div>
          </NavLink>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-blue-50 text-blue-800 border border-blue-100'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-slate-200 text-xs text-slate-600 space-y-1.5">
          <div className="flex items-center justify-between">
            <span className="font-medium">Backend</span>
            {offline ? (
              <span className="inline-flex items-center gap-1 text-red-700 font-medium">
                <span className="h-2 w-2 rounded-full bg-red-600" /> Offline
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 text-emerald-700 font-medium">
                <span className="h-2 w-2 rounded-full bg-emerald-600" /> Connected
              </span>
            )}
          </div>
          {health && (
            <>
              <div className="flex justify-between text-slate-500">
                <span>Embedder</span>
                <span className="font-mono truncate max-w-[120px]">{health.embedding_model}</span>
              </div>
              <div className="flex justify-between text-slate-500">
                <span>LLM Mode</span>
                <span className="font-mono">
                  {health.llm_configured ? health.llm_provider : 'retrieval-only'}
                </span>
              </div>
            </>
          )}
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 min-w-0 overflow-y-auto">
        <div className="max-w-7xl mx-auto p-6 lg:p-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
