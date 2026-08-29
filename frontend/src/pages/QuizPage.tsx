import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, CheckCircle } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card } from '../components/Common/Card';
import type { QuizStartResponse } from '../types';

export default function QuizPage() {
  const { slug, difficulty } = useParams<{ slug: string; difficulty: string }>();
  const navigate = useNavigate();
  const [quiz, setQuiz] = useState<QuizStartResponse | null>(null);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [current, setCurrent] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.post('/quizzes/start', { technology: slug, difficulty })
      .then((r) => setQuiz(r.data))
      .catch(() => setError('Failed to start quiz.'))
      .finally(() => setLoading(false));
  }, [slug, difficulty]);

  const question = quiz?.questions[current];

  const answeredCount = useMemo(
    () => Object.values(answers).filter((v) => v !== undefined).length,
    [answers],
  );

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (!quiz) return;
      if (e.key >= '1' && e.key <= String(question?.options.length ?? 0)) {
        const idx = Number(e.key) - 1;
        if (question) setAnswers((prev) => ({ ...prev, [question.id]: idx }));
      } else if (e.key === 'ArrowLeft' && current > 0) {
        setCurrent((c) => c - 1);
      } else if (e.key === 'ArrowRight' && current < quiz.total - 1) {
        setCurrent((c) => c + 1);
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [quiz, current, question]);

  if (loading) return <Loading message="Preparing quiz..." />;
  if (error || !quiz || !question) return <div className="max-w-4xl mx-auto px-4 py-10"><ErrorState message={error || 'Quiz not found'} /></div>;

  const select = (idx: number) => setAnswers((prev) => ({ ...prev, [question.id]: idx }));

  const submit = async () => {
    setSubmitting(true);
    try {
      const payload = {
        answers: quiz.questions.map((q) => ({
          question_id: q.id,
          selected_index: answers[q.id] ?? null,
        })),
      };
      const r = await api.post(`/quizzes/${quiz.attempt_id}/submit`, payload);
      navigate(`/quiz/result/${quiz.attempt_id}`, { state: r.data });
    } catch {
      setError('Failed to submit quiz.');
      setSubmitting(false);
    }
  };

  const progress = ((current + 1) / quiz.total) * 100;

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <div className="flex items-center justify-between mb-6">
        <Link to={`/technology/${slug}`} className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm">
          <ArrowLeft className="w-4 h-4" /> Exit quiz
        </Link>
        <span className="text-sm text-slate-400">{answeredCount}/{quiz.total} answered</span>
      </div>

      <div className="w-full bg-slate-800 rounded-full h-2 mb-8">
        <div className="bg-indigo-500 h-2 rounded-full transition-all" style={{ width: `${progress}%` }} />
      </div>

      <Card className="p-6 md:p-8">
        <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">
          Question {current + 1} of {quiz.total}
        </p>
        <h1 className="text-xl font-semibold text-white leading-relaxed whitespace-pre-wrap">{question.question}</h1>

        <div className="mt-6 space-y-3" role="radiogroup" aria-label="Answer options">
          {question.options.map((opt, idx) => {
            const selected = answers[question.id] === idx;
            return (
              <button
                key={idx}
                role="radio"
                aria-checked={selected}
                onClick={() => select(idx)}
                className={`w-full text-left flex items-start gap-3 px-4 py-3 rounded-lg border transition-colors ${
                  selected
                    ? 'border-indigo-500 bg-indigo-500/15 text-white'
                    : 'border-brand-border bg-brand-surface hover:border-slate-600 text-slate-300'
                }`}
              >
                <span className={`flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold flex-shrink-0 ${
                  selected ? 'bg-indigo-500 text-white' : 'bg-slate-700 text-slate-300'
                }`}>
                  {String.fromCharCode(65 + idx)}
                </span>
                <span className="flex-1">{opt}</span>
                {selected && <CheckCircle className="w-5 h-5 text-indigo-400 flex-shrink-0" />}
              </button>
            );
          })}
        </div>

        <div className="flex items-center justify-between mt-8">
          <button
            onClick={() => setCurrent((c) => Math.max(0, c - 1))}
            disabled={current === 0}
            className="px-4 py-2 rounded-lg text-sm bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            <ArrowLeft className="w-4 h-4 inline mr-1" /> Previous
          </button>
          {current < quiz.total - 1 ? (
            <button
              onClick={() => setCurrent((c) => c + 1)}
              className="px-4 py-2 rounded-lg text-sm bg-indigo-600 hover:bg-indigo-500 transition-colors"
            >
              Next <ArrowRight className="w-4 h-4 inline ml-1" />
            </button>
          ) : (
            <button
              onClick={submit}
              disabled={submitting}
              className="px-6 py-2 rounded-lg text-sm bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 transition-colors font-medium"
            >
              {submitting ? 'Submitting...' : 'Submit Quiz'}
            </button>
          )}
        </div>
      </Card>

      <div className="flex flex-wrap gap-2 mt-6 justify-center">
        {quiz.questions.map((q, i) => (
          <button
            key={q.id}
            onClick={() => setCurrent(i)}
            aria-label={`Go to question ${i + 1}`}
            className={`w-9 h-9 rounded-lg text-xs font-medium transition-colors ${
              i === current
                ? 'bg-indigo-600 text-white'
                : answers[q.id] !== undefined
                  ? 'bg-emerald-600/30 text-emerald-300 border border-emerald-700'
                  : 'bg-slate-800 text-slate-400 border border-brand-border hover:border-slate-600'
            }`}
          >
            {i + 1}
          </button>
        ))}
      </div>
    </div>
  );
}
