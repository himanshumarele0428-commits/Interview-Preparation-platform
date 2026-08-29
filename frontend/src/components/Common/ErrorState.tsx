import { AlertTriangle } from 'lucide-react';

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="bg-red-500/10 border border-red-700 rounded-xl p-6 flex items-center gap-3">
      <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0" />
      <p className="text-red-300 text-sm">{message}</p>
    </div>
  );
}
