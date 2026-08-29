import { ReactNode } from 'react';

export function EmptyState({ icon, message, hint }: { icon?: ReactNode; message: string; hint?: string }) {
  return (
    <div className="text-center py-20">
      {icon && <div className="text-slate-600 mb-4 flex justify-center">{icon}</div>}
      <p className="text-slate-300 text-lg font-medium">{message}</p>
      {hint && <p className="text-slate-500 text-sm mt-1">{hint}</p>}
    </div>
  );
}
