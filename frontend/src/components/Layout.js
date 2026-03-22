import React, { useState } from 'react';
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import {
  LayoutDashboard,
  Rss,
  Layers,
  FileText,
  Calendar,
  Users,
  Building2,
  BarChart3,
  Settings,
  LogOut,
  Menu,
  X,
  ChevronDown,
  Zap,
  Plug,
  Brain,
  Server
} from 'lucide-react';

const Layout = () => {
  const { t } = useTranslation();
  const { user, workspaces, currentWorkspace, switchWorkspace, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [workspaceDropdown, setWorkspaceDropdown] = useState(false);

  const currentWorkspaceData = workspaces.find(w => w.id === currentWorkspace);

  const navItems = [
    { path: '/', icon: LayoutDashboard, label: t('nav.dashboard') },
    { path: '/sources', icon: Rss, label: t('nav.sources') },
    { path: '/stories', icon: Layers, label: t('nav.stories') },
    { path: '/content', icon: FileText, label: t('nav.content') },
    { path: '/schedule', icon: Calendar, label: t('nav.schedule') },
    { path: '/brands', icon: Building2, label: t('nav.brands') },
    { path: '/analytics', icon: BarChart3, label: t('nav.analytics') },
  ];

  const adminItems = [
    { path: '/admin/integrations', icon: Plug, label: 'Platform Entegrasyonları' },
    { path: '/admin/ai-providers', icon: Brain, label: 'AI Provider' },
    { path: '/admin/task-assignments', icon: Zap, label: 'Görev Atamaları' },
    { path: '/admin/system', icon: Server, label: 'Sistem Ayarları' },
  ];

  const handleLogout = () => {
    logout();
    navigate('/auth');
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Sidebar */}
      <aside className={`fixed top-0 left-0 z-40 h-screen transition-transform ${
        sidebarOpen ? 'translate-x-0' : '-translate-x-full'
      } md:translate-x-0`}>
        <div className="h-full w-64 bg-card border-r flex flex-col">
          {/* Logo */}
          <div className="p-4 border-b">
            <div className="flex items-center gap-2">
              <div className="p-2 rounded-lg bg-primary text-primary-foreground">
                <Zap className="h-5 w-5" />
              </div>
              <div>
                <h1 className="font-bold text-lg">SignalForge</h1>
                <p className="text-xs text-muted-foreground">AI News Engine</p>
              </div>
            </div>
          </div>

          {/* Workspace Selector */}
          <div className="p-4 border-b">
            <div className="relative">
              <button
                onClick={() => setWorkspaceDropdown(!workspaceDropdown)}
                className="w-full flex items-center justify-between p-2 rounded-lg hover:bg-accent text-sm"
              >
                <span className="truncate">{currentWorkspaceData?.name || 'Çalışma Alanı Seç'}</span>
                <ChevronDown className="h-4 w-4 flex-shrink-0" />
              </button>
              
              {workspaceDropdown && workspaces.length > 1 && (
                <div className="absolute top-full left-0 right-0 mt-1 bg-popover border rounded-lg shadow-lg z-50">
                  {workspaces.map((ws) => (
                    <button
                      key={ws.id}
                      onClick={() => {
                        switchWorkspace(ws.id);
                        setWorkspaceDropdown(false);
                      }}
                      className={`w-full text-left p-2 hover:bg-accent text-sm ${
                        ws.id === currentWorkspace ? 'bg-accent' : ''
                      }`}
                    >
                      {ws.name}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
            {navItems.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${
                    isActive
                      ? 'bg-primary text-primary-foreground'
                      : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground'
                  }`
                }
              >
                <item.icon className="h-5 w-5" />
                <span>{item.label}</span>
              </NavLink>
            ))}

            {/* Admin Section */}
            <div className="pt-4 mt-4 border-t">
              <p className="px-3 text-xs font-semibold text-muted-foreground mb-2">YÖNETİM</p>
              {adminItems.map((item) => (
                <NavLink
                  key={item.path}
                  to={item.path}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${
                      isActive
                        ? 'bg-primary text-primary-foreground'
                        : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground'
                    }`
                  }
                >
                  <item.icon className="h-5 w-5" />
                  <span className="text-sm">{item.label}</span>
                </NavLink>
              ))}
            </div>
          </nav>

          {/* User section */}
          <div className="p-4 border-t">
            <div className="flex items-center gap-3 mb-3">
              <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center">
                <span className="text-sm font-medium text-primary">
                  {user?.name?.charAt(0).toUpperCase()}
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{user?.name}</p>
                <p className="text-xs text-muted-foreground truncate">{user?.email}</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-2 px-3 py-2 text-sm text-muted-foreground hover:text-destructive hover:bg-destructive/10 rounded-lg transition-colors"
            >
              <LogOut className="h-4 w-4" />
              <span>{t('auth.logout')}</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile menu button */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="fixed top-4 left-4 z-50 p-2 rounded-lg bg-card border md:hidden"
      >
        {sidebarOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
      </button>

      {/* Main content */}
      <main className="md:ml-64 min-h-screen">
        <div className="p-6">
          <Outlet />
        </div>
      </main>

      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-30 md:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
    </div>
  );
};

export default Layout;
