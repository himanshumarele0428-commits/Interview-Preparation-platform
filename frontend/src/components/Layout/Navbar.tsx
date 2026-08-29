import { NavLink } from 'react-router-dom';
import { LayoutDashboard, BarChart3, Code2, Sparkles } from 'lucide-react';

export default function Navbar() {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive ? 'bg-indigo-600 text-white' : 'text-slate-300 hover:bg-slate-800 hover:text-white'
    }`;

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
          <div className="text-xs text-slate-500 hidden sm:block">
            JavaScript · TypeScript · Playwright
          </div>
        </div>
      </div>
    </nav>
  );
}
