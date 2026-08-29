import { Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Layout/Navbar';
import { ErrorBoundary } from './components/Common/ErrorBoundary';
import { AISettingsProvider } from './context/AISettingsContext';
import { AISettingsModal } from './components/AI/AISettingsModal';
import DashboardPage from './pages/DashboardPage';
import TechnologyPage from './pages/TechnologyPage';
import QuizPage from './pages/QuizPage';
import QuizResultPage from './pages/QuizResultPage';
import CodingListPage from './pages/CodingListPage';
import CodingEditorPage from './pages/CodingEditorPage';
import ProgressPage from './pages/ProgressPage';
import GenerateQuestionPage from './pages/GenerateQuestionPage';

export default function App() {
  return (
    <AISettingsProvider>
      <div className="min-h-screen bg-brand-bg text-slate-200">
        <Navbar />
        <AISettingsModal />
        <ErrorBoundary>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/technology/:slug" element={<TechnologyPage />} />
            <Route path="/quiz/:slug/:difficulty" element={<QuizPage />} />
            <Route path="/quiz/result/:attemptId" element={<QuizResultPage />} />
            <Route path="/coding/:slug" element={<CodingListPage />} />
            <Route path="/coding/:slug/:problemId" element={<CodingEditorPage />} />
            <Route path="/progress" element={<ProgressPage />} />
            <Route path="/generate" element={<GenerateQuestionPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </ErrorBoundary>
      </div>
    </AISettingsProvider>
  );
}
