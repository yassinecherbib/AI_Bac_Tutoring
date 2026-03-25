import { useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Navbar } from './components/layout/Navbar';
import { HomePage } from './pages/HomePage';
import { AuthPage } from './pages/AuthPage';
import { ExamListPage } from './pages/ExamListPage';
import { ExamDetailPage } from './pages/ExamDetailPage';
import { ExercisePage } from './pages/ExercisePage';
import { ExamPracticePage } from './pages/ExamPracticePage';
import { AdminDashboard } from './pages/admin/AdminDashboard';
import { ConceptGapPage } from './pages/ConceptGapPage';
import { useAuthStore } from './store/authStore';
import { useDarkModeStore } from './store/darkModeStore';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, staleTime: 30_000 },
  },
});

function AppContent() {
  const loadFromStorage = useAuthStore((s) => s.loadFromStorage);
  const isDark = useDarkModeStore((s) => s.isDark);

  useEffect(() => {
    loadFromStorage();
  }, [loadFromStorage]);

  // Keep <html> class in sync with dark mode state
  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDark]);

  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/auth/login" element={<AuthPage />} />
        <Route path="/auth/register" element={<AuthPage />} />
        <Route path="/exams" element={<ExamListPage />} />
        <Route path="/exams/:examId" element={<ExamDetailPage />} />
        <Route path="/exercises/:exerciseId" element={<ExercisePage />} />
        <Route path="/practice/:year" element={<ExamPracticePage />} />
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/concept-gaps" element={<ConceptGapPage />} />
      </Routes>
    </>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppContent />
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
