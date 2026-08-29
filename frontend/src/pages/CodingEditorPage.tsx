import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import CodeMirror from '@uiw/react-codemirror';
import { javascript } from '@codemirror/lang-javascript';
import { ArrowLeft, Play, Send, CheckCircle, XCircle, Lightbulb } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card } from '../components/Common/Card';
import { Badge } from '../components/Common/Badge';
import { runInBrowser, type RunResult } from '../utils/jsRunner';
import type { CodingQuestionDetail, CodingSubmitResponse } from '../types';

const difficultyColor: Record<string, 'green' | 'amber' | 'red'> = {
  low: 'green',
  medium: 'amber',
  high: 'red',
};

function fmt(v: unknown): string {
  if (v === null || v === undefined) return String(v);
  return JSON.stringify(v);
}

export default function CodingEditorPage() {
  const { slug, problemId } = useParams<{ slug: string; problemId: string }>();
  const [detail, setDetail] = useState<CodingQuestionDetail | null>(null);
  const [code, setCode] = useState('');
  const [runResults, setRunResults] = useState<RunResult[] | null>(null);
  const [submitResult, setSubmitResult] = useState<CodingSubmitResponse | null>(null);
  const [running, setRunning] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get(`/coding/questions/${problemId}`)
      .then((r) => {
        setDetail(r.data);
        setCode(r.data.starter_code);
      })
      .catch(() => setError('Failed to load problem.'))
      .finally(() => setLoading(false));
  }, [problemId]);

  if (loading) return <Loading message="Loading problem..." />;
  if (error || !detail) return <div className="max-w-6xl mx-auto px-4 py-10"><ErrorState message={error || 'Problem not found'} /></div>;

  const handleRun = () => {
    setRunning(true);
    setSubmitResult(null);
    setRunResults(null);
    // Browser-side execution uses visible test cases only.
    setTimeout(() => {
      try {
        const results = runInBrowser(
          code,
          detail.function_name,
          detail.visible_tests.map((t) => ({ args: t.args, expected: t.expected, description: t.description })),
        );
        setRunResults(results);
      } catch (e) {
        setRunResults([{
          label: 'Error', passed: false, input: null, expected: null, actual: null,
          error: e instanceof Error ? e.message : String(e), logs: [],
        }]);
      } finally {
        setRunning(false);
      }
    }, 0);
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setSubmitResult(null);
    try {
      const r = await api.post('/coding/submit', { question_id: detail.id, slug: detail.slug, code });
      setSubmitResult(r.data);
    } catch {
      setError('Failed to submit solution.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <Link to={`/coding/${slug}`} className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm mb-6">
        <ArrowLeft className="w-4 h-4" /> All challenges
      </Link>

      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">{detail.title}</h1>
          <div className="flex items-center gap-2 mt-2">
            <Badge color={difficultyColor[detail.difficulty]}>{detail.difficulty}</Badge>
            <span className="text-sm text-slate-500 capitalize">{detail.topic.replace(/-/g, ' ')}</span>
          </div>
        </div>
        {detail.expected_complexity && (
          <span className="text-xs text-slate-500 hidden md:block">Expected: {detail.expected_complexity}</span>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Problem statement */}
        <div className="space-y-4">
          <Card className="p-5">
            <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Problem</h2>
            <p className="text-slate-300 leading-relaxed whitespace-pre-wrap">{detail.problem_statement}</p>
            {detail.input_format && <p className="text-slate-400 text-sm mt-3"><strong className="text-slate-300">Input:</strong> {detail.input_format}</p>}
            {detail.output_format && <p className="text-slate-400 text-sm mt-1"><strong className="text-slate-300">Output:</strong> {detail.output_format}</p>}
            {detail.constraints && <p className="text-slate-400 text-sm mt-1"><strong className="text-slate-300">Constraints:</strong> {detail.constraints}</p>}
          </Card>

          <Card className="p-5">
            <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Examples</h2>
            <div className="space-y-3">
              {detail.examples.map((ex, i) => (
                <div key={i} className="bg-brand-surface border border-brand-border rounded-lg p-3 font-mono text-sm">
                  <p className="text-slate-300">Input: {ex.input}</p>
                  <p className="text-emerald-300 mt-1">Output: {ex.output}</p>
                </div>
              ))}
            </div>
          </Card>

          {detail.hints.length > 0 && (
            <Card className="p-5">
              <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3 flex items-center gap-2">
                <Lightbulb className="w-4 h-4 text-amber-400" /> Hints
              </h2>
              <ul className="list-disc list-inside space-y-1 text-sm text-slate-300">
                {detail.hints.map((h, i) => <li key={i}>{h}</li>)}
              </ul>
            </Card>
          )}
        </div>

        {/* Editor + results */}
        <div className="space-y-4">
          <Card className="overflow-hidden">
            <div className="flex items-center justify-between px-4 py-2 border-b border-brand-border bg-brand-surface">
              <span className="text-xs text-slate-400 font-mono">JavaScript</span>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleRun}
                  disabled={running}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm bg-slate-700 hover:bg-slate-600 disabled:opacity-50 transition-colors"
                >
                  <Play className="w-4 h-4" /> {running ? 'Running...' : 'Run'}
                </button>
                <button
                  onClick={handleSubmit}
                  disabled={submitting}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 transition-colors"
                >
                  <Send className="w-4 h-4" /> {submitting ? 'Submitting...' : 'Submit'}
                </button>
              </div>
            </div>
            <CodeMirror
              value={code}
              height="380px"
              theme="dark"
              extensions={[javascript()]}
              onChange={(val) => setCode(val)}
              className="text-sm"
            />
          </Card>

          {runResults && (
            <Card className="p-5">
              <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Run Output</h2>
              <div className="space-y-2">
                {runResults.map((r, i) => (
                  <div key={i} className={`p-3 rounded-lg border ${r.passed ? 'border-emerald-700 bg-emerald-500/10' : 'border-rose-700 bg-rose-500/10'}`}>
                    <div className="flex items-center gap-2">
                      {r.passed ? <CheckCircle className="w-4 h-4 text-emerald-400" /> : <XCircle className="w-4 h-4 text-rose-400" />}
                      <span className="text-sm font-medium text-white">{r.label}</span>
                    </div>
                    {r.error && <p className="text-rose-300 text-xs mt-1 font-mono">{r.error}</p>}
                    {!r.error && (
                      <div className="text-xs text-slate-400 mt-1 font-mono">
                        <span>Input: {fmt(r.input)}</span> · <span>Expected: {fmt(r.expected)}</span> · <span>Got: {fmt(r.actual)}</span>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {submitResult && (
            <Card className="p-5">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">Submit Results</h2>
                <Badge color={submitResult.status === 'PASSED' ? 'green' : submitResult.status === 'ERROR' ? 'red' : 'amber'}>
                  {submitResult.status}
                </Badge>
              </div>
              <p className="text-2xl font-bold text-white mb-4">
                {submitResult.tests_passed}/{submitResult.tests_total} tests passed
              </p>
              <div className="space-y-2">
                {submitResult.results.map((r, i) => (
                  <div key={i} className={`p-3 rounded-lg border ${r.passed ? 'border-emerald-700 bg-emerald-500/10' : 'border-rose-700 bg-rose-500/10'}`}>
                    <div className="flex items-center gap-2">
                      {r.passed ? <CheckCircle className="w-4 h-4 text-emerald-400" /> : <XCircle className="w-4 h-4 text-rose-400" />}
                      <span className="text-sm font-medium text-white">{r.label}</span>
                    </div>
                    {r.error && <p className="text-rose-300 text-xs mt-1 font-mono">{r.error}</p>}
                    {!r.error && r.status !== 'ERROR' && !r.label.startsWith('Hidden') && (
                      <div className="text-xs text-slate-400 mt-1 font-mono">
                        <span>Input: {fmt(r.input)}</span> · <span>Expected: {fmt(r.expected)}</span> · <span>Got: {fmt(r.actual)}</span>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {error && <ErrorState message={error} />}
        </div>
      </div>
    </div>
  );
}
