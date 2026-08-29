import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, CheckCircle, XCircle, Eye, EyeOff } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card, StatCard } from '../components/Common/Card';
import type { QuizResultResponse } from '../types';

export default function QuizResultPage() {
  const { attemptId } = useParams<{ attemptId: string }>();
  const [result, setResult] = useState<QuizResultResponse | null>(null);
  const [revealed, setRevealed] = useState<Record<string, boolean>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get(`/quizzes/${attemptId}/result`)
      .then((r) => setResult(r.data))
      .catch(() => setError('Failed to load results.'))
      .finally(() => setLoading(false));
  }, [attemptId]);

  if (loading) return <Loading message="Loading results..." />;
  if (error || !result) return <div className="max-w-4xl mx-auto px-4 py-10"><ErrorState message={error || 'Result not found'} /></div>;

  const pctColor = result.percentage >= 70 ? 'green' : result.percentage >= 40 ? 'amber' : 'red';

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <Link to="/" className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm mb-6">
        <ArrowLeft className="w-4 h-4" /> Back to dashboard
      </Link>

      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-white">Quiz Results</h1>
        <p className="text-slate-400 mt-1 capitalize">{result.technology} · {result.difficulty}</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
        <StatCard label="Total" value={result.total} accent="indigo" />
        <StatCard label="Correct" value={result.correct} accent="green" />
        <StatCard label="Wrong" value={result.wrong} accent="red" />
        <StatCard label="Unanswered" value={result.unanswered} accent="amber" />
        <StatCard label="Score" value={`${result.percentage}%`} accent={pctColor} />
      </div>

      <div className="space-y-4">
        {result.questions.map((q, i) => {
          const isRevealed = revealed[q.id];
          return (
            <Card key={q.id} className="p-5">
              <div className="flex items-start gap-3">
                {q.is_correct ? (
                  <CheckCircle className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
                ) : q.selected_index === null ? (
                  <span className="w-5 h-5 rounded-full border border-slate-600 flex-shrink-0 mt-0.5" />
                ) : (
                  <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0 mt-0.5" />
                )}
                <div className="flex-1">
                  <p className="text-slate-400 text-xs">Question {i + 1}</p>
                  <p className="text-white font-medium whitespace-pre-wrap">{q.question}</p>

                  <div className="mt-3 space-y-1.5">
                    {q.options.map((opt, oi) => {
                      const isCorrect = oi === q.correct_index;
                      const isSelected = oi === q.selected_index;
                      return (
                        <div
                          key={oi}
                          className={`px-3 py-1.5 rounded-lg text-sm border ${
                            isCorrect
                              ? 'border-emerald-700 bg-emerald-500/10 text-emerald-300'
                              : isSelected && !isCorrect
                                ? 'border-rose-700 bg-rose-500/10 text-rose-300'
                                : 'border-brand-border text-slate-400'
                          }`}
                        >
                          {opt} {isCorrect && '✓'}
                        </div>
                      );
                    })}
                  </div>

                  <button
                    onClick={() => setRevealed((p) => ({ ...p, [q.id]: !p[q.id] }))}
                    className="mt-3 inline-flex items-center gap-2 text-sm text-indigo-400 hover:text-indigo-300"
                  >
                    {isRevealed ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    {isRevealed ? 'Hide Answer' : 'Show Answer'}
                  </button>

                  {isRevealed && (
                    <div className="mt-3 p-4 rounded-lg bg-brand-surface border border-brand-border">
                      <p className="text-sm text-slate-300">{q.explanation}</p>
                    </div>
                  )}
                </div>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
