import React, { createContext, useContext, useEffect, useState } from 'react';
import api from '../api/client';

export type AIProvider = 'gemini' | 'groq' | 'builtin';

export interface AISettings {
  provider: AIProvider;
  apiKey: string;
  model: string;
}

interface AISettingsContextType {
  settings: AISettings;
  connectionStatus: 'untested' | 'testing' | 'connected' | 'error';
  statusMessage: string;
  isModalOpen: boolean;
  setIsModalOpen: (open: boolean) => void;
  updateSettings: (newSettings: Partial<AISettings>) => void;
  saveSettings: (newSettings: AISettings) => void;
  testConnection: (customSettings?: AISettings) => Promise<boolean>;
  clearSettings: () => void;
}

const STORAGE_KEY = 'interview_prep_ai_settings_v1';

const defaultModels: Record<AIProvider, string> = {
  gemini: 'gemini-1.5-flash',
  groq: 'llama-3.3-70b-versatile',
  builtin: '',
};

const AISettingsContext = createContext<AISettingsContextType | null>(null);

export const AISettingsProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [settings, setSettings] = useState<AISettings>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        return JSON.parse(saved);
      }
    } catch {
      // ignore
    }
    return {
      provider: 'builtin',
      apiKey: '',
      model: '',
    };
  });

  const [connectionStatus, setConnectionStatus] = useState<'untested' | 'testing' | 'connected' | 'error'>('untested');
  const [statusMessage, setStatusMessage] = useState<string>('');
  const [isModalOpen, setIsModalOpen] = useState(false);

  useEffect(() => {
    // If user has saved credentials, mark status appropriately
    if (settings.apiKey && settings.provider !== 'builtin') {
      setConnectionStatus('untested');
      setStatusMessage('Key saved. Click Test Connection to verify.');
    }
  }, []);

  const updateSettings = (newSettings: Partial<AISettings>) => {
    setSettings((prev) => {
      const updated = { ...prev, ...newSettings };
      if (newSettings.provider && newSettings.provider !== prev.provider) {
        updated.model = defaultModels[newSettings.provider] || '';
      }
      return updated;
    });
  };

  const saveSettings = (newSettings: AISettings) => {
    setSettings(newSettings);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(newSettings));
    } catch {
      // ignore
    }
  };

  const clearSettings = () => {
    const cleared: AISettings = {
      provider: 'builtin',
      apiKey: '',
      model: '',
    };
    setSettings(cleared);
    setConnectionStatus('untested');
    setStatusMessage('');
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore
    }
  };

  const testConnection = async (customSettings?: AISettings): Promise<boolean> => {
    const target = customSettings || settings;

    if (target.provider === 'builtin') {
      setConnectionStatus('connected');
      setStatusMessage('Using built-in question generator bank.');
      return true;
    }

    if (!target.apiKey.trim()) {
      setConnectionStatus('error');
      setStatusMessage('Please enter an API Key to test.');
      return false;
    }

    setConnectionStatus('testing');
    setStatusMessage(`Testing connection with ${target.provider.toUpperCase()}...`);

    try {
      const resp = await api.post('/ai/test-connection', {
        provider: target.provider,
        api_key: target.apiKey.trim(),
        model: target.model || defaultModels[target.provider],
      });

      if (resp.data && resp.data.success) {
        setConnectionStatus('connected');
        setStatusMessage(resp.data.message || 'Connected successfully!');
        return true;
      } else {
        setConnectionStatus('error');
        setStatusMessage(resp.data?.message || 'Connection test failed.');
        return false;
      }
    } catch (err: any) {
      setConnectionStatus('error');
      const msg = err.response?.data?.detail || err.response?.data?.message || err.message || 'Connection failed.';
      setStatusMessage(`Error: ${msg}`);
      return false;
    }
  };

  return (
    <AISettingsContext.Provider
      value={{
        settings,
        connectionStatus,
        statusMessage,
        isModalOpen,
        setIsModalOpen,
        updateSettings,
        saveSettings,
        testConnection,
        clearSettings,
      }}
    >
      {children}
    </AISettingsContext.Provider>
  );
};

export const useAISettings = () => {
  const ctx = useContext(AISettingsContext);
  if (!ctx) {
    throw new Error('useAISettings must be used within an AISettingsProvider');
  }
  return ctx;
};
