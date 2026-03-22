import React, { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [workspaces, setWorkspaces] = useState([]);
  const [currentWorkspace, setCurrentWorkspace] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    const token = localStorage.getItem('signalforge_token');
    if (!token) {
      setLoading(false);
      return;
    }

    try {
      const [userRes, workspacesRes] = await Promise.all([
        authAPI.me(),
        authAPI.workspaces()
      ]);
      setUser(userRes.data);
      setWorkspaces(workspacesRes.data);
      
      // Set first workspace as current if none selected
      const savedWorkspace = localStorage.getItem('signalforge_workspace');
      if (savedWorkspace && workspacesRes.data.find(w => w.id === savedWorkspace)) {
        setCurrentWorkspace(savedWorkspace);
      } else if (workspacesRes.data.length > 0) {
        setCurrentWorkspace(workspacesRes.data[0].id);
        localStorage.setItem('signalforge_workspace', workspacesRes.data[0].id);
      }
    } catch (err) {
      console.error('Auth check failed:', err);
      localStorage.removeItem('signalforge_token');
    } finally {
      setLoading(false);
    }
  };

  const login = async (email, password) => {
    try {
      setError(null);
      const response = await authAPI.login(email, password);
      localStorage.setItem('signalforge_token', response.data.access_token);
      await checkAuth();
      return true;
    } catch (err) {
      setError(err.response?.data?.detail || 'Giriş başarısız');
      return false;
    }
  };

  const register = async (data) => {
    try {
      setError(null);
      const response = await authAPI.register(data);
      localStorage.setItem('signalforge_token', response.data.access_token);
      await checkAuth();
      return true;
    } catch (err) {
      setError(err.response?.data?.detail || 'Kayıt başarısız');
      return false;
    }
  };

  const logout = () => {
    localStorage.removeItem('signalforge_token');
    localStorage.removeItem('signalforge_workspace');
    setUser(null);
    setWorkspaces([]);
    setCurrentWorkspace(null);
  };

  const switchWorkspace = (workspaceId) => {
    setCurrentWorkspace(workspaceId);
    localStorage.setItem('signalforge_workspace', workspaceId);
  };

  return (
    <AuthContext.Provider value={{
      user,
      workspaces,
      currentWorkspace,
      loading,
      error,
      login,
      register,
      logout,
      switchWorkspace,
      isAuthenticated: !!user
    }}>
      {children}
    </AuthContext.Provider>
  );
};
