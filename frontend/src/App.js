import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Toaster } from './components/ui/toaster';

// Pages
import Auth from './pages/Auth';
import Dashboard from './pages/Dashboard';
import Sources from './pages/Sources';
import Stories from './pages/Stories';
import Content from './pages/Content';
import Schedule from './pages/Schedule';
import Brands from './pages/Brands';
import Analytics from './pages/Analytics';
import Integrations from './pages/Admin/Integrations';
import AIProviders from './pages/Admin/AIProviders';
import TaskAssignments from './pages/Admin/TaskAssignments';
import SystemSettings from './pages/Admin/SystemSettings';
import Layout from './components/Layout';

// Protected Route wrapper
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/auth" replace />;
  }
  
  return children;
};

const AppRoutes = () => {
  const { isAuthenticated, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Yükleniyor...</p>
        </div>
      </div>
    );
  }
  
  return (
    <Routes>
      <Route path="/auth" element={
        isAuthenticated ? <Navigate to="/" replace /> : <Auth />
      } />
      
      <Route path="/" element={
        <ProtectedRoute>
          <Layout />
        </ProtectedRoute>
      }>
        <Route index element={<Dashboard />} />
        <Route path="sources" element={<Sources />} />
        <Route path="stories" element={<Stories />} />
        <Route path="content" element={<Content />} />
        <Route path="schedule" element={<Schedule />} />
        <Route path="brands" element={<Brands />} />
        <Route path="analytics" element={<Analytics />} />
        <Route path="admin/integrations" element={<Integrations />} />
        <Route path="admin/ai-providers" element={<AIProviders />} />
        <Route path="admin/task-assignments" element={<TaskAssignments />} />
        <Route path="admin/system" element={<SystemSettings />} />
      </Route>
      
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
};

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
        <Toaster />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
