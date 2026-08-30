import { useEffect, useState, useRef } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  RefreshCw,
  Eye,
  EyeOff,
  Sparkles,
  FileCode,
  Braces,
  MonitorPlay,
  CheckCircle2,
  XCircle,
  History,
  Bot,
  BrainCircuit,
  Settings2,
  KeyRound,
  Lock,
  ExternalLink,
} from 'lucide-react';
import api from '../api/client';
import { useAISettings } from '../context/AISettingsContext';
import { Loading } from '../components/Common/Loading';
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
  logical: 'Logical / Code',
};

export default function GenerateQuestionPage() {
  const { settings, setIsModalOpen, connectionStatus } = useAISettings();
  const [technologies, setTechnologies] = useState<Technology[]>([]);
  const [tech, setTech] = useState('javascript');
  const [category, setCategory] = useState<string>('definition');
  const [question, setQuestion] = useState<GeneratedQuestion | null>(null);
  const [revealed, setRevealed] = useState(false);
  const [selected, setSelected] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  // Track session history to avoid duplicate questions and let user review past questions
  const [historyList, setHistoryList] = useState<GeneratedQuestion[]>([]);
  const seenTextsRef = useRef<Set<string>>(new Set());

  const hasApiKey = Boolean(settings.apiKey && settings.apiKey.trim() && settings.provider !== 'builtin');
  const isOpenAI = settings.provider === 'openai';

  useEffect(() => {
    api.get('/technologies')
      .then((r) => setTechnologies(r.data))
      .catch(() => setError('Failed to load technologies.'))
      .finally(() => setLoading(false));
  }, []);

  const generate = async (overrideTech?: string, overrideCategory?: string) => {
    // Check if API Key is configured before making request
    if (!settings.apiKey || !settings.apiKey.trim() || settings.provider === 'builtin') {
      setError('A valid OpenAI or Google Gemini API Key is required to generate dynamic questions. Please configure your key below.');
      setIsModalOpen(true);
      return;
    }

    const activeTech = overrideTech || tech;
    const activeCategory = overrideCategory || category;

    setGenerating(true);
    setRevealed(false);
    setSelected(null);
    setError('');

    // Prepare exclusion snippet list (keywords from previously generated questions)
    const excludeKeywords = Array.from(seenTextsRef.current)
      .slice(-10)
      .map((q) => q.slice(0, 30).trim().replace(/,/g, ' '))
      .filter(Boolean)
      .join(',');

    try {
      const customHeaders: Record<string, string> = {
        'Cache-Control': 'no-cache',
        Pragma: 'no-cache',
        'X-AI-Provider': settings.provider,
        'X-AI-Api-Key': settings.apiKey.trim(),
      };

      if (settings.model) {
        customHeaders['X-AI-Model'] = settings.model;
      }

      const r = await api.get('/questions/generate', {
        params: {
          technology: activeTech,
          category: activeCategory,
          exclude: excludeKeywords || undefined,
          _t: Date.now(), // Cache-busting timestamp ensures fresh network request
        },
        headers: customHeaders,
      });

      const newQ: GeneratedQuestion = r.data;
      setQuestion(newQ);

      // Track this question text to guarantee uniqueness in future clicks
      seenTextsRef.current.add(newQ.question);

      // Add to session history
      setHistoryList((prev) => {
        const filtered = prev.filter((p) => p.question !== newQ.question);
        return [newQ, ...filtered].slice(0, 15);
      });
    } catch (err: any) {
      const detail = err.response?.data?.detail || err.response?.data?.message || 'Failed to generate dynamic question. Please check your OpenAI or Gemini API key.';
      setError(detail);
      setQuestion(null);
    } finally {
      setGenerating(false);
    }
  };

  const handleTechChange = (newTech: string) => {
    setTech(newTech);
    if (hasApiKey) {
      generate(newTech, category);
    }
  };

  const handleCategoryChange = (newCat: string) => {
    setCategory(newCat);
    if (hasApiKey) {
      generate(tech, newCat);
    }
  };

  if (loading) return <Loading message="Loading generator..." />;

  const techObj = technologies.find((t) => t.slug === tech);
  const techColor = techObj?.color || '#6366f1';
  const Icon = iconMap[techObj?.icon || ''] || FileCode;

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <Link to="/" className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm mb-6 transition-colors">
        <ArrowLeft className="w-4 h-4" /> Back to dashboard
      </Link>

      <div className="text-center mb-8">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 mb-3 text-xs font-semibold uppercase tracking-wider">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Live Dynamic Question Generator</span>
        </div>
        <h1 className="text-3xl font-extrabold text-white tracking-tight">Generate Live AI Interview Questions</h1>
        <p className="text-slate-400 mt-2 max-w-xl mx-auto text-sm leading-relaxed">
          Powered directly by your <strong>OpenAI</strong> (GPT-4o / GPT-4o Mini) or <strong>Google Gemini</strong> API key. Every request produces an authentic, non-repeating interview scenario.
        </p>
      </div>

      {/* AI Key Status & Verification Banner */}
      {!hasApiKey ? (
        <div className="mb-8 p-6 rounded-2xl border border-amber-500/40 bg-gradient-to-r from-amber-500/10 via-slate-900 to-indigo-500/10 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-5">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-amber-500/20 border border-amber-500/40 flex items-center justify-center text-amber-400 flex-shrink-0">
              <Lock className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-bold text-amber-300 uppercase tracking-wider">
                  API Key Required
                </span>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                  OpenAI or Gemini
                </span>
              </div>
              <p className="text-sm text-slate-300 mt-1 max-w-xl">
                To generate live, intelligent interview questions on demand, you must configure and validate either an <strong>OpenAI API Key</strong> (GPT-4o Mini recommended) or a <strong>Google Gemini API Key</strong>.
              </p>
            </div>
          </div>

          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-5 py-3 rounded-xl text-sm font-bold bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-400 hover:to-orange-400 text-slate-950 shadow-lg shadow-orange-500/20 transition-all whitespace-nowrap active:scale-95"
          >
            <KeyRound className="w-4 h-4" />
            Configure & Validate Key
          </button>
        </div>
      ) : (
        <div className="mb-6 p-4 rounded-xl border border-slate-800 bg-slate-900/70 backdrop-blur flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-indigo-600/15 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
              {isOpenAI ? (
                <BrainCircuit className="w-5 h-5 text-green-400" />
              ) : (
                <Bot className="w-5 h-5 text-purple-400" />
              )}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold text-white uppercase tracking-wider">
                  Active AI Key:
                </span>
                <span
                  className={`text-xs font-bold px-2 py-0.5 rounded-full ${
                    isOpenAI
                      ? 'bg-green-500/20 text-green-300 border border-green-500/30'
                      : 'bg-purple-500/20 text-purple-300 border border-purple-500/30'
                  }`}
                >
                  {isOpenAI
                    ? `OpenAI (${settings.model || 'GPT-4o Mini'})`
                    : `Google Gemini (${settings.model || 'Gemini 1.5 Flash'})`}
                </span>
                {connectionStatus === 'connected' ? (
                  <span className="text-[11px] text-emerald-400 flex items-center gap-1 font-medium">
                    <CheckCircle2 className="w-3.5 h-3.5" /> Validated
                  </span>
                ) : (
                  <span className="text-[11px] text-amber-400 flex items-center gap-1 font-medium">
                    <KeyRound className="w-3.5 h-3.5" /> Key Saved
                  </span>
                )}
              </div>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Ready to generate live AI questions using your custom key.
              </p>
            </div>
          </div>

          <button
            onClick={() => setIsModalOpen(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors shadow-sm"
          >
            <Settings2 className="w-3.5 h-3.5 text-indigo-400" />
            Change Key / Provider
          </button>
        </div>
      )}

      {/* Technology & Category Selection Card */}
      <Card className="p-6 mb-8 border border-slate-800 bg-slate-900/60 backdrop-blur-sm">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
              1. Choose Technology
            </label>
            <div className="flex flex-wrap gap-2">
              {technologies.map((t) => {
                const isSelected = tech === t.slug;
                return (
                  <button
                    key={t.slug}
                    onClick={() => handleTechChange(t.slug)}
                    className={`px-4 py-2.5 rounded-lg text-sm font-medium transition-all border flex items-center gap-2 ${
                      isSelected
                        ? 'border-indigo-500 bg-indigo-600/20 text-white shadow-sm shadow-indigo-500/20 ring-1 ring-indigo-500/30'
                        : 'border-slate-800 bg-slate-950/50 text-slate-300 hover:border-slate-700 hover:text-white'
                    }`}
                  >
                    <span className="w-2 h-2 rounded-full" style={{ backgroundColor: t.color || '#6366f1' }} />
                    {t.name}
                  </button>
                );
              })}
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
              2. Choose Question Type
            </label>
            <div className="flex flex-wrap gap-2">
              {Object.keys(categoryLabel).map((c) => {
                const isSelected = category === c;
                return (
                  <button
                    key={c}
                    onClick={() => handleCategoryChange(c)}
                    className={`px-3.5 py-2.5 rounded-lg text-sm transition-all border font-medium ${
                      isSelected
                        ? 'border-indigo-500 bg-indigo-600/20 text-white shadow-sm shadow-indigo-500/20 ring-1 ring-indigo-500/30'
                        : 'border-slate-800 bg-slate-950/50 text-slate-300 hover:border-slate-700 hover:text-white'
                    }`}
                  >
                    {categoryLabel[c]}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        <button
          onClick={() => generate()}
          disabled={generating}
          className="w-full flex items-center justify-center gap-2 px-6 py-3.5 bg-gradient-to-r from-indigo-600 to-indigo-500 hover:from-indigo-500 hover:to-indigo-400 text-white font-semibold rounded-xl transition-all shadow-lg shadow-indigo-500/25 disabled:opacity-50 active:scale-[0.99]"
        >
          <RefreshCw className={`w-4 h-4 ${generating ? 'animate-spin' : ''}`} />
          {generating
            ? 'Generating Live Question via AI...'
            : !hasApiKey
            ? 'Configure API Key to Generate'
            : question
            ? 'Generate Another Unique Question'
            : 'Generate First Question'}
        </button>
      </Card>

      {error && (
        <div className="mb-6 p-4 rounded-xl border border-rose-500/40 bg-rose-950/30 text-rose-300 flex items-start justify-between gap-4">
          <div className="flex items-start gap-3">
            <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-semibold">{error}</p>
              <p className="text-xs text-rose-400/80 mt-1">
                Get an OpenAI key from <a href="https://platform.openai.com/api-keys" target="_blank" rel="noreferrer" className="underline font-bold hover:text-white inline-flex items-center gap-1">platform.openai.com <ExternalLink className="w-3 h-3" /></a> or a Gemini key from <a href="https://aistudio.google.com/app/apikey" target="_blank" rel="noreferrer" className="underline font-bold hover:text-white inline-flex items-center gap-1">aistudio.google.com <ExternalLink className="w-3 h-3" /></a>.
              </p>
            </div>
          </div>
          <button
            onClick={() => setIsModalOpen(true)}
            className="px-3 py-1.5 rounded-lg text-xs font-bold bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 border border-rose-500/40 whitespace-nowrap transition-colors"
          >
            Configure Key
          </button>
        </div>
      )}

      {question && (
        <Card className="p-6 md:p-8 border border-slate-800 bg-slate-900/80 shadow-2xl relative overflow-hidden">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-6 pb-4 border-b border-slate-800/80">
            <div className="flex items-center gap-2.5">
              <div
                className="w-8 h-8 rounded-lg flex items-center justify-center font-bold"
                style={{ backgroundColor: `${techColor}20`, color: techColor }}
              >
                <Icon className="w-4 h-4" />
              </div>
              <Badge color={categoryColor[question.category] || 'indigo'}>
                {categoryLabel[question.category] || question.category}
              </Badge>
              <Badge color="slate">
                <span className="capitalize">{question.difficulty}</span>
              </Badge>
            </div>

            {/* Source indicator badge */}
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-purple-500/15 border border-purple-500/30 text-purple-300">
                {isOpenAI ? (
                  <BrainCircuit className="w-3.5 h-3.5 text-green-400" />
                ) : (
                  <Bot className="w-3.5 h-3.5 text-purple-400" />
                )}
                Live AI Generated ({isOpenAI ? 'OpenAI' : 'Gemini'})
              </span>
            </div>
          </div>

          <div className="text-white text-lg font-medium leading-relaxed mb-6 whitespace-pre-line font-sans">
            {question.question}
          </div>

          <div className="space-y-3" role="radiogroup" aria-label="Answer options">
            {question.options.map((opt, idx) => {
              const isCorrect = idx === question.correct_index;
              const isSelected = idx === selected;

              let itemStyle = 'border-slate-800 bg-slate-950/60 text-slate-200 hover:border-slate-700 hover:bg-slate-950/90';
              let badgeStyle = 'bg-slate-800 text-slate-400';

              if (revealed && isCorrect) {
                itemStyle = 'border-emerald-500/60 bg-emerald-950/30 text-emerald-200 ring-1 ring-emerald-500/30';
                badgeStyle = 'bg-emerald-500 text-slate-950 font-bold';
              } else if (isSelected && !revealed) {
                itemStyle = 'border-indigo-500 bg-indigo-950/40 text-white ring-1 ring-indigo-500/50';
                badgeStyle = 'bg-indigo-600 text-white';
              } else if (revealed && isSelected && !isCorrect) {
                itemStyle = 'border-rose-500/60 bg-rose-950/30 text-rose-200 ring-1 ring-rose-500/30';
                badgeStyle = 'bg-rose-500 text-white';
              }

              return (
                <button
                  key={idx}
                  role="radio"
                  aria-checked={isSelected}
                  disabled={revealed}
                  onClick={() => setSelected(idx)}
                  className={`w-full text-left flex items-start gap-3.5 px-4 py-3.5 rounded-xl border transition-all duration-150 ${itemStyle}`}
                >
                  <span className={`flex items-center justify-center w-6 h-6 rounded-md text-xs flex-shrink-0 transition-colors ${badgeStyle}`}>
                    {String.fromCharCode(65 + idx)}
                  </span>
                  <span className="flex-1 text-sm md:text-base leading-snug">{opt}</span>
                  {revealed && isCorrect && <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0" />}
                  {revealed && isSelected && !isCorrect && <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />}
                </button>
              );
            })}
          </div>

          <div className="mt-6 pt-5 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setRevealed((prev) => !prev)}
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 transition-colors border border-slate-700"
              >
                {revealed ? <EyeOff className="w-4 h-4 text-slate-400" /> : <Eye className="w-4 h-4 text-indigo-400" />}
                {revealed ? 'Hide Explanation' : 'Show Answer & Explanation'}
              </button>
            </div>

            <button
              onClick={() => generate()}
              disabled={generating}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-medium bg-indigo-600 hover:bg-indigo-500 text-white transition-colors disabled:opacity-50 shadow-md shadow-indigo-600/20"
            >
              <RefreshCw className={`w-4 h-4 ${generating ? 'animate-spin' : ''}`} />
              Next Unique Question
            </button>
          </div>

          {revealed && (
            <div className="mt-5 space-y-4 animate-fadeIn">
              {/* Result banner: correct answer + your answer */}
              <div className="p-4 rounded-xl border border-slate-700 bg-slate-950/70">
                <div className="flex items-start gap-3">
                  {selected !== null && selected === question.correct_index ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
                  ) : (
                    <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0 mt-0.5" />
                  )}
                  <div className="min-w-0 space-y-1.5 text-sm">
                    <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                      <span className="text-slate-400 font-medium">Correct answer:</span>
                      <span className="text-emerald-300 font-semibold">
                        {String.fromCharCode(65 + question.correct_index)}. {question.options[question.correct_index]}
                      </span>
                    </div>
                    {selected !== null && selected !== question.correct_index && (
                      <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                        <span className="text-slate-400 font-medium">Your answer:</span>
                        <span className="text-rose-300 font-semibold">
                          {String.fromCharCode(65 + selected)}. {question.options[selected]}
                        </span>
                      </div>
                    )}
                    {selected === null && (
                      <p className="text-slate-400">You did not select an answer for this question.</p>
                    )}
                  </div>
                </div>
              </div>

              {/* Explanation */}
              <div className="p-5 rounded-xl bg-slate-950/70 border border-indigo-500/20">
                <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold uppercase tracking-wider mb-2">
                  <Sparkles className="w-4 h-4" /> Explanation &amp; Insight
                </div>
                {question.explanation && question.explanation.trim() ? (
                  <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">
                    {question.explanation}
                  </p>
                ) : (
                  <p className="text-sm text-slate-300 leading-relaxed">
                    The correct answer is{' '}
                    <span className="text-emerald-300 font-semibold">
                      {String.fromCharCode(65 + question.correct_index)}. {question.options[question.correct_index]}
                    </span>
                    .
                  </p>
                )}
              </div>
            </div>
          )}
        </Card>
      )}

      {/* Session Question History */}
      {historyList.length > 1 && (
        <div className="mt-12">
          <div className="flex items-center gap-2 text-slate-400 text-sm font-semibold uppercase tracking-wider mb-4">
            <History className="w-4 h-4" /> Generated in This Session ({historyList.length})
          </div>
          <div className="space-y-3">
            {historyList.map((item, idx) => (
              <div
                key={idx}
                onClick={() => {
                  setQuestion(item);
                  setRevealed(false);
                  setSelected(null);
                }}
                className="p-4 rounded-xl border border-slate-800 bg-slate-900/40 hover:bg-slate-900/80 hover:border-slate-700 cursor-pointer transition-all flex items-center justify-between gap-4"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span className="text-xs text-slate-500 font-mono">#{historyList.length - idx}</span>
                  <div className="min-w-0">
                    <p className="text-sm text-slate-300 font-medium truncate">{item.question}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-xs text-indigo-400 capitalize">{item.technology}</span>
                      <span className="text-slate-600">•</span>
                      <span className="text-xs text-slate-400 capitalize">{item.category}</span>
                    </div>
                  </div>
                </div>
                <span className="text-xs text-slate-500 hover:text-indigo-400 whitespace-nowrap">Load question →</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
