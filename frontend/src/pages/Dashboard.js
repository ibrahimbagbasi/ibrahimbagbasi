import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { analyticsAPI, healthAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import {
  Rss,
  FileText,
  Layers,
  Send,
  CheckCircle,
  Users,
  TrendingUp,
  RefreshCw,
  Zap
} from 'lucide-react';

const Dashboard = () => {
  const { t } = useTranslation();
  const { user, currentWorkspace } = useAuth();
  const [stats, setStats] = useState(null);
  const [dbStats, setDbStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (currentWorkspace) {
      fetchData();
    }
  }, [currentWorkspace]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [dashboardRes, healthRes] = await Promise.all([
        analyticsAPI.dashboard(currentWorkspace, 7),
        healthAPI.stats()
      ]);
      setStats(dashboardRes.data);
      setDbStats(healthRes.data);
    } catch (error) {
      console.error('Dashboard fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: t('dashboard.stats.sources'),
      value: stats?.sources_active || 0,
      icon: Rss,
      color: 'text-blue-500',
      bgColor: 'bg-blue-500/10'
    },
    {
      title: t('dashboard.stats.items'),
      value: stats?.items_ingested || 0,
      icon: FileText,
      color: 'text-green-500',
      bgColor: 'bg-green-500/10'
    },
    {
      title: t('dashboard.stats.clusters'),
      value: stats?.clusters_created || 0,
      icon: Layers,
      color: 'text-purple-500',
      bgColor: 'bg-purple-500/10'
    },
    {
      title: t('dashboard.stats.posts'),
      value: stats?.posts_generated || 0,
      icon: Send,
      color: 'text-orange-500',
      bgColor: 'bg-orange-500/10'
    },
    {
      title: t('dashboard.stats.published'),
      value: stats?.posts_published || 0,
      icon: CheckCircle,
      color: 'text-emerald-500',
      bgColor: 'bg-emerald-500/10'
    },
    {
      title: t('dashboard.stats.accounts'),
      value: stats?.accounts_active || 0,
      icon: Users,
      color: 'text-pink-500',
      bgColor: 'bg-pink-500/10'
    }
  ];

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">
            {t('dashboard.welcome')}, {user?.name?.split(' ')[0]}! 👋
          </h1>
          <p className="text-muted-foreground">
            Son 7 günlük {t('dashboard.overview').toLowerCase()}
          </p>
        </div>
        <Button onClick={fetchData} variant="outline" size="sm">
          <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
          {t('common.refresh')}
        </Button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {statCards.map((stat, index) => (
          <Card key={index}>
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className={`p-2 rounded-lg ${stat.bgColor}`}>
                  <stat.icon className={`h-5 w-5 ${stat.color}`} />
                </div>
                <div>
                  <p className="text-2xl font-bold">{stat.value}</p>
                  <p className="text-xs text-muted-foreground">{stat.title}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Main Content Grid */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Cluster Status Distribution */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <Layers className="h-5 w-5" />
              Küme Durumları
            </CardTitle>
          </CardHeader>
          <CardContent>
            {stats?.cluster_statuses && Object.keys(stats.cluster_statuses).length > 0 ? (
              <div className="space-y-3">
                {Object.entries(stats.cluster_statuses).map(([status, count]) => (
                  <div key={status} className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Badge variant={
                        status === 'verified' ? 'success' :
                        status === 'new' ? 'info' :
                        status === 'rejected' ? 'destructive' :
                        'secondary'
                      }>
                        {t(`stories.verificationStatuses.${status}`) || status}
                      </Badge>
                    </div>
                    <span className="font-medium">{count}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-sm">{t('common.noData')}</p>
            )}
          </CardContent>
        </Card>

        {/* Category Distribution */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <TrendingUp className="h-5 w-5" />
              Kategori Dağılımı
            </CardTitle>
          </CardHeader>
          <CardContent>
            {stats?.category_distribution && Object.keys(stats.category_distribution).length > 0 ? (
              <div className="space-y-3">
                {Object.entries(stats.category_distribution).slice(0, 6).map(([category, count]) => (
                  <div key={category} className="flex items-center justify-between">
                    <span className="text-sm">
                      {t(`categories.${category}`) || category}
                    </span>
                    <div className="flex items-center gap-2">
                      <div className="w-24 h-2 bg-muted rounded-full overflow-hidden">
                        <div 
                          className="h-full bg-primary rounded-full"
                          style={{ 
                            width: `${Math.min(100, (count / Math.max(...Object.values(stats.category_distribution))) * 100)}%` 
                          }}
                        />
                      </div>
                      <span className="font-medium text-sm w-8 text-right">{count}</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-sm">{t('common.noData')}</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Zap className="h-5 w-5" />
            {t('dashboard.quickActions')}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <Button variant="outline" className="h-auto py-4 flex-col gap-2" asChild>
              <a href="/sources">
                <Rss className="h-5 w-5" />
                <span className="text-xs">Kaynak Ekle</span>
              </a>
            </Button>
            <Button variant="outline" className="h-auto py-4 flex-col gap-2" asChild>
              <a href="/stories">
                <Layers className="h-5 w-5" />
                <span className="text-xs">Haberleri İncele</span>
              </a>
            </Button>
            <Button variant="outline" className="h-auto py-4 flex-col gap-2" asChild>
              <a href="/content">
                <FileText className="h-5 w-5" />
                <span className="text-xs">İçerik Üret</span>
              </a>
            </Button>
            <Button variant="outline" className="h-auto py-4 flex-col gap-2" asChild>
              <a href="/schedule">
                <Send className="h-5 w-5" />
                <span className="text-xs">Zamanlama</span>
              </a>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Database Stats (Debug) */}
      {dbStats && (
        <Card className="border-dashed">
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">
              Veritabanı İstatistikleri (Geliştirici)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 md:grid-cols-5 gap-4 text-xs">
              {Object.entries(dbStats).map(([key, value]) => (
                <div key={key} className="text-center p-2 bg-muted rounded">
                  <p className="font-mono font-bold">{value}</p>
                  <p className="text-muted-foreground">{key}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default Dashboard;
