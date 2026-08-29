import React, { useState } from 'react';
import {
  X,
  Sparkles,
  Zap,
  KeyRound,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  Eye,
  EyeOff,
  Cpu,
  Database,
  RefreshCw,
  Save,
  Trash2,
} from 'lucide-react';
import { useAISettings, type AIProvider } from '../../context/AISettingsContext';

export const AISettingsModal: React.FC = () => {
  const {
    settings,
    connectionStatus,
    statusMessage,
    isModalOpen,
    setIsModalOpen,
    saveSettings,
    testConnection,
    clearSettings,
  } = useAISettings();

  const [provider, setProvider] = useState<AIProvider>(settings.provider || 'builtin');
  const [apiKey, setApiKey] = useState<string>(settings.apiKey || '');
  const [model, setModel] = useState<string>(settings.model || '');
  const [showKey, setShowKey] = useState<boolean>(false);
  const [savedSuccess, setSavedSuccess] = useState<boolean>(false);

  // Sync state when modal opens
  React.useEffect(() => {
    if (isModalOpen) {
      setProvider(settings.provider || 'builtin');
      setApiKey(settings.apiKey || '');
      setModel(settings.model || '');
      setSavedSuccess(false);
    }
  }, [isModalOpen, settings]);

  if (!isModalOpen) return null;

  const handleProviderSelect = (p: AIProvider) => {
    setProvider(p);
    if (p === 'groq') {
      setModel('llama-3.3-70b-versatile');
    } else if (p === 'gemini') {
      setModel('gemini-1.5-flash');
    } else {
      setModel('');
    }
  };

  const handleTest = async () => {
    setSavedSuccess(false);
    await testConnection({ provider, apiKey, model });
  };

  const handleSave = () => {
    saveSettings({ provider, apiKey, model });
    setSavedSuccess(true);
    setTimeout(() => {
      setSavedSuccess(false);
      setIsModalOpen(false);
    }, 1200);
  };

  const handleClear = () => {
    clearSettings();
    setProvider('builtin');
    setApiKey('');
    setModel('');
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm animate-fadeIn">
      <div className="w-full max-w-xl bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="px-6 py-5 border-b border-slate-800/80 flex items-center justify-between bg-slate-950/40">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-indigo-500/15 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white leading-tight">AI Provider & API Key Settings</h2>
              <p className="text-xs text-slate-400">Connect your own Groq or Google Gemini API key</p>
            </div>
          </div>
          <button
            onClick={() => setIsModalOpen(false)}
            className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-6 overflow-y-auto">
          {/* Provider Selection */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">
              1. Select AI Engine
            </label>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {/* Groq Card */}
              <button
                type="button"
                onClick={() => handleProviderSelect('groq')}
                className={`p-3.5 rounded-xl border text-left transition-all flex flex-col justify-between gap-2 ${
                  provider === 'groq'
                    ? 'border-orange-500 bg-orange-500/10 ring-1 ring-orange-500/40'
                    : 'border-slate-800 bg-slate-950/50 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-sm text-white flex items-center gap-1.5">
                    <Zap className="w-4 h-4 text-orange-400" /> Groq
                  </span>
                  {provider === 'groq' && <CheckCircle2 className="w-4 h-4 text-orange-400" />}
                </div>
                <span className="text-[11px] text-slate-400">Ultra-fast LLaMA 3.3 models</span>
              </button>

              {/* Gemini Card */}
              <button
                type="button"
                onClick={() => handleProviderSelect('gemini')}
                className={`p-3.5 rounded-xl border text-left transition-all flex flex-col justify-between gap-2 ${
                  provider === 'gemini'
                    ? 'border-indigo-500 bg-indigo-500/10 ring-1 ring-indigo-500/40'
                    : 'border-slate-800 bg-slate-950/50 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-sm text-white flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4 text-indigo-400" /> Google Gemini
                  </span>
                  {provider === 'gemini' && <CheckCircle2 className="w-4 h-4 text-indigo-400" />}
                </div>
                <span className="text-[11px] text-slate-400">Gemini 1.5/2.0 Flash intelligence</span>
              </button>

              {/* Built-in Engine Card */}
              <button
                type="button"
                onClick={() => handleProviderSelect('builtin')}
                className={`p-3.5 rounded-xl border text-left transition-all flex flex-col justify-between gap-2 ${
                  provider === 'builtin'
                    ? 'border-emerald-500 bg-emerald-500/10 ring-1 ring-emerald-500/40'
                    : 'border-slate-800 bg-slate-950/50 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-sm text-white flex items-center gap-1.5">
                    <Database className="w-4 h-4 text-emerald-400" /> Built-in Bank
                  </span>
                  {provider === 'builtin' && <CheckCircle2 className="w-4 h-4 text-emerald-400" />}
                </div>
                <span className="text-[11px] text-slate-400">Pre-seeded & procedural bank</span>
              </button>
            </div>
          </div>

          {/* API Key & Model Configuration */}
          {provider !== 'builtin' && (
            <div className="space-y-4 pt-2">
              {/* API Key Input */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                    <KeyRound className="w-3.5 h-3.5 text-indigo-400" />
                    {provider === 'groq' ? 'Groq API Key' : 'Google Gemini API Key'}
                  </label>
                  <a
                    href={
                      provider === 'groq'
                        ? 'https://console.groq.com/keys'
                        : 'https://aistudio.google.com/app/apikey'
                    }
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs text-indigo-400 hover:text-indigo-300 inline-flex items-center gap-1 font-medium transition-colors"
                  >
                    Get Free {provider === 'groq' ? 'Groq' : 'Gemini'} Key <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
                <div className="relative">
                  <input
                    type={showKey ? 'text' : 'password'}
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder={provider === 'groq' ? 'gsk_...' : 'AIzaSy...'}
                    className="w-full px-4 py-3 bg-slate-950/80 border border-slate-800 rounded-xl text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 text-sm font-mono pr-12"
                  />
                  <button
                    type="button"
                    onClick={() => setShowKey(!showKey)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300 p-1"
                  >
                    {showKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                <p className="text-[11px] text-slate-500 mt-1.5">
                  Your API key is securely stored in your browser session/localStorage and is never persisted to any shared database.
                </p>
              </div>

              {/* Model Selector */}
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                  Model Selection
                </label>
                <select
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                  className="w-full px-4 py-2.5 bg-slate-950/80 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-indigo-500 text-sm"
                >
                  {provider === 'groq' ? (
                    <>
                      <option value="llama-3.3-70b-versatile">LLaMA 3.3 70B Versatile (Recommended)</option>
                      <option value="llama-3.1-8b-instant">LLaMA 3.1 8B Instant (Ultra Fast)</option>
                      <option value="mixtral-8x7b-32768">Mixtral 8x7B (32k Context)</option>
                      <option value="gemma2-9b-it">Gemma 2 9B IT</option>
                    </>
                  ) : (
                    <>
                      <option value="gemini-1.5-flash">Gemini 1.5 Flash (Recommended)</option>
                      <option value="gemini-2.0-flash">Gemini 2.0 Flash (Latest)</option>
                      <option value="gemini-1.5-pro">Gemini 1.5 Pro (Deep Analysis)</option>
                    </>
                  )}
                </select>
              </div>
            </div>
          )}

          {/* Connection Status Message */}
          {statusMessage && (
            <div
              className={`p-3.5 rounded-xl border flex items-start gap-2.5 text-xs ${
                connectionStatus === 'connected'
                  ? 'bg-emerald-950/30 border-emerald-500/40 text-emerald-300'
                  : connectionStatus === 'error'
                  ? 'bg-rose-950/30 border-rose-500/40 text-rose-300'
                  : 'bg-indigo-950/30 border-indigo-500/30 text-indigo-300'
              }`}
            >
              {connectionStatus === 'connected' ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
              ) : connectionStatus === 'error' ? (
                <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
              ) : (
                <RefreshCw className="w-4 h-4 text-indigo-400 animate-spin flex-shrink-0 mt-0.5" />
              )}
              <span className="leading-relaxed">{statusMessage}</span>
            </div>
          )}

          {savedSuccess && (
            <div className="p-3 rounded-xl bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 text-xs font-semibold flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              Configuration saved successfully!
            </div>
          )}
        </div>

        {/* Footer Actions */}
        <div className="px-6 py-4 border-t border-slate-800/80 bg-slate-950/50 flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={handleClear}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium text-slate-400 hover:text-rose-400 hover:bg-slate-800 transition-colors"
          >
            <Trash2 className="w-3.5 h-3.5" /> Clear Settings
          </button>

          <div className="flex items-center gap-2.5">
            {provider !== 'builtin' && (
              <button
                type="button"
                onClick={handleTest}
                disabled={connectionStatus === 'testing' || !apiKey.trim()}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors disabled:opacity-50"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${connectionStatus === 'testing' ? 'animate-spin' : ''}`} />
                Test Connection
              </button>
            )}

            <button
              type="button"
              onClick={handleSave}
              className="inline-flex items-center gap-2 px-5 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-md shadow-indigo-600/20 transition-all"
            >
              <Save className="w-3.5 h-3.5" /> Save Configuration
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
