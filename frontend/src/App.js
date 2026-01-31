import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from './components/ui/sonner';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { BookingProvider } from './contexts/BookingContext';

// Pages
import Landing from './pages/Landing';
import Auth from './pages/Auth';
import Services from './pages/Services';
import BookingWizard from './pages/BookingWizard';
import Dashboard from './pages/Dashboard';
import AdminPanel from './pages/AdminPanel';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

// Protected Route Component
function ProtectedRoute({ children, adminOnly = false }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-accent border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/auth" replace />;
  }

  if (adminOnly && user.role !== 'admin') {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BookingProvider>
          <BrowserRouter>
            <div className="App">
              <Routes>
                <Route path="/" element={<Landing />} />
                <Route path="/auth" element={<Auth />} />
                <Route path="/services" element={<Services />} />
                <Route
                  path="/book"
                  element={
                    <ProtectedRoute>
                      <BookingWizard />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute>
                      <Dashboard />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/admin"
                  element={
                    <ProtectedRoute adminOnly>
                      <AdminPanel />
                    </ProtectedRoute>
                  }
                />
                <Route path="/payment/success" element={<PaymentSuccess />} />
                <Route path="/payment/cancel" element={<PaymentCancel />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
              <Toaster position="top-right" richColors />
            </div>
          </BrowserRouter>
        </BookingProvider>
      </AuthProvider>
    </QueryClientProvider>
  );
}

// Payment Success Page
function PaymentSuccess() {
  const [searchParams] = React.useState(new URLSearchParams(window.location.search));
  const sessionId = searchParams.get('session_id');
  const [status, setStatus] = React.useState('checking');

  React.useEffect(() => {
    if (sessionId) {
      checkPaymentStatus(sessionId);
    }
  }, [sessionId]);

  const checkPaymentStatus = async (sid) => {
    const api = (await import('./api')).default;
    let attempts = 0;
    const maxAttempts = 5;

    const poll = async () => {
      try {
        const response = await api.get(`/payments/status/${sid}`);
        if (response.data.payment_status === 'paid') {
          setStatus('success');
        } else if (attempts < maxAttempts) {
          attempts++;
          setTimeout(poll, 2000);
        } else {
          setStatus('timeout');
        }
      } catch (error) {
        setStatus('error');
      }
    };

    poll();
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-6">
      <div className="text-center max-w-md">
        {status === 'checking' && (
          <>
            <div className="w-12 h-12 border-4 border-accent border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <h1 className="text-3xl font-heading mb-4">Processing Payment...</h1>
            <p className="text-muted-foreground">Please wait while we confirm your payment.</p>
          </>
        )}
        {status === 'success' && (
          <>
            <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <h1 className="text-3xl font-heading mb-4">Payment Successful!</h1>
            <p className="text-muted-foreground mb-6">Your appointment has been confirmed.</p>
            <a href="/dashboard" className="inline-block bg-primary text-white px-8 py-3 rounded-full hover:bg-primary/90">
              View Appointments
            </a>
          </>
        )}
        {status === 'error' && (
          <>
            <h1 className="text-3xl font-heading mb-4">Payment Error</h1>
            <p className="text-muted-foreground mb-6">There was an issue processing your payment.</p>
            <a href="/dashboard" className="inline-block bg-primary text-white px-8 py-3 rounded-full hover:bg-primary/90">
              Back to Dashboard
            </a>
          </>
        )}
      </div>
    </div>
  );
}

function PaymentCancel() {
  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-6">
      <div className="text-center max-w-md">
        <h1 className="text-3xl font-heading mb-4">Payment Cancelled</h1>
        <p className="text-muted-foreground mb-6">Your payment was cancelled. No charges were made.</p>
        <a href="/book" className="inline-block bg-primary text-white px-8 py-3 rounded-full hover:bg-primary/90">
          Try Again
        </a>
      </div>
    </div>
  );
}

export default App;
