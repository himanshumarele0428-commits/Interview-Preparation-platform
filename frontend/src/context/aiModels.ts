import type { AIProvider } from './AISettingsContext';

export interface AIModelOption {
  id: string;
  label: string;
  hint?: string;
  recommended?: boolean;
}

export interface AIModelGroup {
  group: string;
  models: AIModelOption[];
}

const openaiGroups: AIModelGroup[] = [
  {
    group: 'GPT-5.6 (Flagship)',
    models: [
      { id: 'gpt-5.6-sol', label: 'GPT-5.6 Sol', hint: 'Flagship reasoning & coding', recommended: true },
      { id: 'gpt-5.6-terra', label: 'GPT-5.6 Terra', hint: 'Balanced intelligence & cost' },
      { id: 'gpt-5.6-luna', label: 'GPT-5.6 Luna', hint: 'Cost-sensitive, high-volume' },
    ],
  },
  {
    group: 'GPT-5.2 / GPT-5 (Legacy flagship)',
    models: [
      { id: 'gpt-5.2', label: 'GPT-5.2', hint: 'Previous flagship' },
      { id: 'gpt-5-mini', label: 'GPT-5 Mini', hint: 'Fast & affordable' },
      { id: 'gpt-5', label: 'GPT-5', hint: 'General-purpose' },
    ],
  },
  {
    group: 'GPT-4.1 (Current workhorse)',
    models: [
      { id: 'gpt-4.1', label: 'GPT-4.1', hint: 'Balanced coding & reasoning' },
      { id: 'gpt-4.1-mini', label: 'GPT-4.1 Mini', hint: 'Fast, low cost' },
      { id: 'gpt-4.1-nano', label: 'GPT-4.1 Nano', hint: 'Cheapest' },
    ],
  },
  {
    group: 'GPT-4o (Classic)',
    models: [
      { id: 'gpt-4o', label: 'GPT-4o', hint: 'Multimodal flagship' },
      { id: 'gpt-4o-mini', label: 'GPT-4o Mini', hint: 'Fast & affordable' },
    ],
  },
  {
    group: 'o-series (Reasoning)',
    models: [
      { id: 'o4-mini', label: 'o4-mini', hint: 'Fast reasoning' },
      { id: 'o3-mini', label: 'o3-mini', hint: 'Reasoning, budget' },
      { id: 'o3', label: 'o3', hint: 'Deep reasoning' },
      { id: 'o1', label: 'o1', hint: 'Advanced reasoning' },
      { id: 'o1-mini', label: 'o1-mini', hint: 'Faster reasoning' },
    ],
  },
  {
    group: 'Legacy',
    models: [
      { id: 'gpt-4-turbo', label: 'GPT-4 Turbo', hint: '128k context' },
      { id: 'gpt-4', label: 'GPT-4', hint: 'Legacy' },
      { id: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo', hint: 'Budget' },
    ],
  },
];

const geminiGroups: AIModelGroup[] = [
  {
    group: 'Gemini 3 (Latest)',
    models: [
      { id: 'gemini-3.7-flash', label: 'Gemini 3.7 Flash', hint: 'Latest & most capable Flash', recommended: true },
      { id: 'gemini-3.6-flash', label: 'Gemini 3.6 Flash', hint: 'Previous-gen Flash' },
      { id: 'gemini-3.5-flash', label: 'Gemini 3.5 Flash', hint: 'Legacy Flash' },
      { id: 'gemini-3.5-flash-lite', label: 'Gemini 3.5 Flash-Lite', hint: 'Fastest & most cost-effective' },
      { id: 'gemini-3.1-flash-lite', label: 'Gemini 3.1 Flash-Lite', hint: 'Frontier-class at low cost' },
      { id: 'gemini-3.1-pro-preview', label: 'Gemini 3.1 Pro (Preview)', hint: 'Advanced intelligence' },
      { id: 'gemini-3-flash-preview', label: 'Gemini 3 Flash (Preview)', hint: 'Frontier-class performance' },
    ],
  },
  {
    group: 'Gemini 2.5',
    models: [
      { id: 'gemini-2.5-pro', label: 'Gemini 2.5 Pro', hint: 'Deep reasoning & coding' },
      { id: 'gemini-2.5-flash', label: 'Gemini 2.5 Flash', hint: 'Balanced speed' },
      { id: 'gemini-2.5-flash-lite', label: 'Gemini 2.5 Flash-Lite', hint: 'Fast & affordable' },
    ],
  },
  {
    group: 'Gemini 2.0 (Deprecated)',
    models: [
      { id: 'gemini-2.0-flash', label: 'Gemini 2.0 Flash', hint: 'Shut down' },
      { id: 'gemini-2.0-flash-lite', label: 'Gemini 2.0 Flash-Lite', hint: 'Shut down' },
    ],
  },
  {
    group: 'Gemini 1.5 (Classic)',
    models: [
      { id: 'gemini-1.5-pro', label: 'Gemini 1.5 Pro', hint: 'Deep analysis' },
      { id: 'gemini-1.5-flash', label: 'Gemini 1.5 Flash', hint: 'Fast & popular' },
    ],
  },
];

export const modelCatalog: Record<Exclude<AIProvider, 'builtin'>, AIModelGroup[]> = {
  openai: openaiGroups,
  gemini: geminiGroups,
};

export function getDefaultModel(provider: AIProvider): string {
  if (provider === 'openai') return 'gpt-5.6-sol';
  if (provider === 'gemini') return 'gemini-3.7-flash';
  return '';
}
