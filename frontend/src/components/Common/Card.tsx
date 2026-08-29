import { ReactNode } from 'react';

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return (
    <div className={`bg-brand-card border border-brand-border rounded-xl ${className}`}>
      {children}
    </div>
  );
}

export function StatCard({
  label,
  value,
  icon,
  accent = 'indigo',
}: {
  label: string;
  value: string | number;
  icon?: ReactNode;
  accent?: 'indigo' | 'green' | 'red' | 'amber' | 'blue';
}) {
  const accents: Record<string, string> = {
    indigo: 'border-l-indigo-500 text-indigo-400',
    green: 'border-l-emerald-500 text-emerald-400',
    red: 'border-l-rose-500 text-rose-400',
    amber: 'border-l-amber-500 text-amber-400',
    blue: 'border-l-blue-500 text-blue-400',
  };
  return (
    <div className={`bg-brand-card border border-brand-border border-l-4 ${accents[accent]} rounded-xl p-4 flex items-center justify-between`}>
      <div>
        <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">{label}</p>
        <p className="text-2xl font-bold text-white mt-1">{value}</p>
      </div>
      {icon && <span className="text-slate-500">{icon}</span>}
    </div>
  );
}
