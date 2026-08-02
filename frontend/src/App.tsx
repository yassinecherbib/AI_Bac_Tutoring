import { lazy, Suspense, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Navbar } from './components/layout/Navbar';
import { useAuthStore } from './store/authStore';
import { useDarkModeStore } from './store/darkModeStore';

// Lazy-loaded pages — each becomes its own JS chunk, only loaded when visited
const HomePage = lazy(() => import('./pages/HomePage').then(m => ({ default: m.HomePage })));
const AuthPage = lazy(() => import('./pages/AuthPage').then(m => ({ default: m.AuthPage })));
const ExamListPage = lazy(() => import('./pages/ExamListPage').then(m => ({ default: m.ExamListPage })));
const ExamDetailPage = lazy(() => import('./pages/ExamDetailPage').then(m => ({ default: m.ExamDetailPage })));
const ExercisePage = lazy(() => import('./pages/ExercisePage').then(m => ({ default: m.ExercisePage })));
const ExamPracticePage = lazy(() => import('./pages/ExamPracticePage').then(m => ({ default: m.ExamPracticePage })));
const AdminDashboard = lazy(() => import('./pages/admin/AdminDashboard').then(m => ({ default: m.AdminDashboard })));
const ConceptGapPage = lazy(() => import('./pages/ConceptGapPage').then(m => ({ default: m.ConceptGapPage })));

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, staleTime: 60_000 },
  },
});

// Minimal loading fallback — no spinner, just prevents layout flash
function PageLoader() {
  return (
    <div style={{
      minHeight: 'calc(100vh - 4rem)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
    }}>
      <div className="spinner" style={{ width: 32, height: 32, borderWidth: 3 }} />
    </div>
  );
}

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
      <Suspense fallback={<PageLoader />}>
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
      </Suspense>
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
