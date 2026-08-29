import { NavLink } from 'react-router-dom';
import { LayoutDashboard, BarChart3, Code2, Sparkles, Settings2, BrainCircuit, Bot, Database } from 'lucide-react';
import { useAISettings } from '../../context/AISettingsContext';

export default function Navbar() {
  const { settings, setIsModalOpen, connectionStatus } = useAISettings();

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive ? 'bg-indigo-600 text-white' : 'text-slate-300 hover:bg-slate-800 hover:text-white'
    }`;

  const isConnected = connectionStatus === 'connected';

  return (
    <nav className="bg-brand-surface/80 backdrop-blur border-b border-brand-border sticky top-0 z-10">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-8">
            <NavLink to="/" className="flex items-center gap-2 text-white font-bold text-lg">
              <Code2 className="w-6 h-6 text-indigo-400" />
              <span>Interview Prep</span>
            </NavLink>
            <div className="hidden md:flex items-center gap-1">
              <NavLink to="/" end className={linkClass}>
                <LayoutDashboard className="w-4 h-4" /> Dashboard
              </NavLink>
              <NavLink to="/progress" className={linkClass}>
                <BarChart3 className="w-4 h-4" /> Progress
              </NavLink>
              <NavLink to="/generate" className={linkClass}>
                <Sparkles className="w-4 h-4" /> Generate
              </NavLink>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {/* AI Settings Trigger */}
            <button
              onClick={() => setIsModalOpen(true)}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                settings.provider === 'openai'
                  ? 'border-green-500/40 bg-green-500/10 text-green-300 hover:bg-green-500/20'
                  : settings.provider === 'gemini'
                  ? 'border-purple-500/40 bg-purple-500/10 text-purple-300 hover:bg-purple-500/20'
                  : 'border-slate-700 bg-slate-800/80 text-slate-300 hover:border-slate-600'
              }`}
              title="Configure AI Provider (OpenAI / Gemini)"
            >
              {settings.provider === 'openai' ? (
                <BrainCircuit className="w-3.5 h-3.5 text-green-400" />
              ) : settings.provider === 'gemini' ? (
                <Bot className="w-3.5 h-3.5 text-purple-400" />
              ) : (
                <Database className="w-3.5 h-3.5 text-slate-400" />
              )}
              <span>
                {settings.provider === 'openai'
                  ? 'OpenAI'
                  : settings.provider === 'gemini'
                  ? 'Gemini AI'
                  : 'AI Settings'}
              </span>
              <span
                className={`w-2 h-2 rounded-full ${
                  isConnected
                    ? 'bg-emerald-400 shadow-sm shadow-emerald-400/80'
                    : settings.apiKey
                    ? 'bg-amber-400'
                    : 'bg-slate-500'
                }`}
              />
              <Settings2 className="w-3.5 h-3.5 text-slate-400 ml-0.5" />
            </button>

            <div className="text-xs text-slate-500 hidden lg:block border-l border-slate-800 pl-3">
              JS · TS · Playwright
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
}
