interface BadgeProps {
  children: React.ReactNode;
  color?: 'indigo' | 'green' | 'red' | 'amber' | 'slate' | 'blue';
}

const colorMap: Record<string, string> = {
  indigo: 'bg-indigo-500/15 text-indigo-300 border-indigo-600',
  green: 'bg-emerald-500/15 text-emerald-300 border-emerald-600',
  red: 'bg-rose-500/15 text-rose-300 border-rose-600',
  amber: 'bg-amber-500/15 text-amber-300 border-amber-600',
  slate: 'bg-slate-500/15 text-slate-300 border-slate-600',
  blue: 'bg-blue-500/15 text-blue-300 border-blue-600',
};

export function Badge({ children, color = 'slate' }: BadgeProps) {
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${colorMap[color]}`}>
      {children}
    </span>
  );
}
