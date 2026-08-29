import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, RefreshCw, Eye, EyeOff, Sparkles, FileCode, Braces, MonitorPlay } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card } from '../components/Common/Card';
import { Badge } from '../components/Common/Badge';
import type { GeneratedQuestion, Technology } from '../types';

const iconMap: Record<string, typeof FileCode> = { FileCode, Braces, MonitorPlay };

const categoryColor: Record<string, 'indigo' | 'green' | 'amber' | 'blue'> = {
  definition: 'indigo',
  'use-case': 'green',
  'real-world': 'blue',
  logical: 'amber',
};

const categoryLabel: Record<string, string> = {
  definition: 'Definition',
  'use-case': 'Use Case',
  'real-world': 'Real-world',
  logical: 'Logical',
};

export default function GenerateQuestionPage() {
  const [technologies, setTechnologies] = useState<Technology[]>([]);
  const [tech, setTech] = useState('javascript');
  const [category, setCategory] = useState<string>('definition');
  const [question, setQuestion] = useState<GeneratedQuestion | null>(null);
  const [revealed, setRevealed] = useState(false);
  const [selected, setSelected] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/technologies')
      .then((r) => setTechnologies(r.data))
      .catch(() => setError('Failed to load technologies.'))
      .finally(() => setLoading(false));
  }, []);

  const generate = async () => {
    setGenerating(true);
    setRevealed(false);
    setSelected(null);
    setError('');
    try {
      const r = await api.get('/questions/generate', { params: { technology: tech, category } });
      setQuestion(r.data);
    } catch {
      setError('Failed to generate a question.');
      setQuestion(null);
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <Loading message="Loading generator..." />;

  const techColor = technologies.find((t) => t.slug === tech)?.color || '#6366f1';
  const Icon = iconMap[technologies.find((t) => t.slug === tech)?.icon || ''] || FileCode;

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <Link to="/" className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm mb-6">
        <ArrowLeft className="w-4 h-4" /> Back to dashboard
      </Link>

      <div className="text-center mb-8">
        <div className="inline-flex items-center gap-2 text-indigo-400 mb-2">
          <Sparkles className="w-5 h-5" />
          <span className="text-sm font-semibold uppercase tracking-wider">Practice Generator</span>
        </div>
        <h1 className="text-3xl font-bold text-white">Generate a Fresh Question</h1>
        <p className="text-slate-400 mt-2 max-w-xl mx-auto">
          Pick a technology and question type, then generate a new interview question on demand — with the answer.
        </p>
      </div>

      <Card className="p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm text-slate-400 mb-2">Technology</label>
            <div className="flex flex-wrap gap-2">
              {technologies.map((t) => (
                <button
                  key={t.slug}
                  onClick={() => setTech(t.slug)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors border ${
                    tech === t.slug
                      ? 'border-indigo-500 bg-indigo-500/15 text-white'
                      : 'border-brand-border bg-brand-surface text-slate-300 hover:border-slate-600'
                  }`}
                >
                  {t.name}
                </button>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Question Type</label>
            <div className="flex flex-wrap gap-2">
              {Object.keys(categoryLabel).map((c) => (
                <button
                  key={c}
                  onClick={() => setCategory(c)}
                  className={`px-3 py-2 rounded-lg text-sm transition-colors border ${
                    category === c
                      ? 'border-indigo-500 bg-indigo-500/15 text-white'
                      : 'border-brand-border bg-brand-surface text-slate-300 hover:border-slate-600'
                  }`}
                >
                  {categoryLabel[c]}
                </button>
              ))}
            </div>
          </div>
        </div>

        <button
          onClick={generate}
          disabled={generating}
          className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${generating ? 'animate-spin' : ''}`} />
          {generating ? 'Generating...' : 'Generate New Question'}
        </button>
      </Card>

      {error && <div className="mb-6"><ErrorState message={error} /></div>}

      {question && (
        <Card className="p-6 md:p-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: `${techColor}1a`, color: techColor }}>
              <Icon className="w-4 h-4" />
            </div>
            <Badge color={categoryColor[question.category]}>{categoryLabel[question.category]}</Badge>
            <Badge color="slate">{question.difficulty}</Badge>
          </div>

          <h2 className="text-xl font-semibold text-white leading-relaxed">{question.question}</h2>

          <div className="mt-5 space-y-3" role="radiogroup" aria-label="Answer options">
            {question.options.map((opt, idx) => {
              const isCorrect = idx === question.correct_index;
              const isSelected = idx === selected;
              let cls = 'border-brand-border bg-brand-surface text-slate-300 hover:border-slate-600';
              if (revealed && isCorrect) cls = 'border-emerald-600 bg-emerald-500/10 text-emerald-300';
              else if (isSelected && !revealed) cls = 'border-indigo-500 bg-indigo-500/15 text-white';
              else if (revealed && isSelected && !isCorrect) cls = 'border-rose-600 bg-rose-500/10 text-rose-300';
              return (
                <button
                  key={idx}
                  role="radio"
                  aria-checked={isSelected}
                  disabled={revealed}
                  onClick={() => setSelected(idx)}
                  className={`w-full text-left flex items-start gap-3 px-4 py-3 rounded-lg border transition-colors ${cls}`}
                >
                  <span className="flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold flex-shrink-0 bg-slate-700 text-slate-300">
                    {String.fromCharCode(65 + idx)}
                  </span>
                  <span className="flex-1">{opt}</span>
                  {revealed && isCorrect && <span className="text-emerald-400">✓</span>}
                </button>
              );
            })}
          </div>

          <div className="mt-6 flex items-center gap-3">
            <button
              onClick={() => setRevealed((p) => !p)}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm bg-slate-800 hover:bg-slate-700 transition-colors"
            >
              {revealed ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              {revealed ? 'Hide Answer' : 'Show Answer'}
            </button>
            <button
              onClick={generate}
              disabled={generating}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm bg-indigo-600 hover:bg-indigo-500 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`w-4 h-4 ${generating ? 'animate-spin' : ''}`} /> Another
            </button>
          </div>

          {revealed && (
            <div className="mt-4 p-4 rounded-lg bg-brand-surface border border-brand-border">
              <p className="text-sm text-slate-300">{question.explanation}</p>
            </div>
          )}
        </Card>
      )}
    </div>
  );
}
