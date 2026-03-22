import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { analyticsAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import {
  BarChart3, TrendingUp, Rss, FileText, RefreshCw, Loader2
} from 'lucide-react';

const Analytics = () => {
  const { t } = useTranslation();
  const { currentWorkspace } = useAuth();
  const [dashboard, setDashboard] = useState(null);
  const [trends, setTrends] = useState(null);
  const [sourcePerf, setSourcePerf] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (currentWorkspace) {
      fetchData();
    }
  }, [currentWorkspace]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [dashRes, trendsRes, sourceRes] = await Promise.all([
        analyticsAPI.dashboard(currentWorkspace, 7),
        analyticsAPI.trends(currentWorkspace, 7),
        analyticsAPI.sources(currentWorkspace, 30)
      ]);
      setDashboard(dashRes.data);
      setTrends(trendsRes.data);
      setSourcePerf(sourceRes.data);
    } catch (error) {
      console.error('Analytics fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center py-24">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{t('analytics.title')}</h1>
          <p className="text-muted-foreground">Performans ve trend analizi</p>
        </div>
        <Button onClick={fetchData} variant="outline" size="sm">
          <RefreshCw className="h-4 w-4 mr-2" />
          {t('common.refresh')}
        </Button>
      </div>

      {/* Overview Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-blue-500/10">
                <Rss className="h-5 w-5 text-blue-500" />
              </div>
              <div>
                <p className="text-2xl font-bold">{dashboard?.sources_active || 0}</p>
                <p className="text-xs text-muted-foreground">Aktif Kaynak</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-green-500/10">
                <FileText className="h-5 w-5 text-green-500" />
              </div>
              <div>
                <p className="text-2xl font-bold">{dashboard?.items_ingested || 0}</p>
                <p className="text-xs text-muted-foreground">Toplanan İçerik</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-purple-500/10">
                <BarChart3 className="h-5 w-5 text-purple-500" />
              </div>
              <div>
                <p className="text-2xl font-bold">{dashboard?.clusters_created || 0}</p>
                <p className="text-xs text-muted-foreground">Haber Kümesi</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-orange-500/10">
                <TrendingUp className="h-5 w-5 text-orange-500" />
              </div>
              <div>
                <p className="text-2xl font-bold">{dashboard?.posts_published || 0}</p>
                <p className="text-xs text-muted-foreground">Yayınlanan</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Top Keywords */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <TrendingUp className="h-5 w-5" />
              Trend Anahtar Kelimeler
            </CardTitle>
          </CardHeader>
          <CardContent>
            {trends?.top_keywords?.length > 0 ? (
              <div className="space-y-3">
                {trends.top_keywords.slice(0, 10).map((item, index) => (
                  <div key={index} className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-medium w-6">{index + 1}.</span>
                      <Badge variant="outline">{item._id}</Badge>
                    </div>
                    <div className="flex items-center gap-4">
                      <span className="text-sm text-muted-foreground">
                        {item.count} haber
                      </span>
                      <div className="w-16 h-2 bg-muted rounded-full overflow-hidden">
                        <div 
                          className="h-full bg-primary rounded-full"
                          style={{ 
                            width: `${Math.min(100, (item.count / trends.top_keywords[0].count) * 100)}%` 
                          }}
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">{t('common.noData')}</p>
            )}
          </CardContent>
        </Card>

        {/* Category Trends */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <BarChart3 className="h-5 w-5" />
              Kategori Trendleri
            </CardTitle>
          </CardHeader>
          <CardContent>
            {trends?.category_trends?.length > 0 ? (
              <div className="space-y-3">
                {trends.category_trends.map((item, index) => (
                  <div key={index} className="flex items-center justify-between">
                    <span className="text-sm">
                      {t(`categories.${item._id}`) || item._id}
                    </span>
                    <div className="flex items-center gap-4">
                      <span className="text-sm text-muted-foreground">
                        {item.count} haber
                      </span>
                      <span className="text-sm font-medium">
                        Güven: {((item.avg_trust_score || 0) * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">{t('common.noData')}</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Source Performance */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Rss className="h-5 w-5" />
            Kaynak Performansı (Son 30 Gün)
          </CardTitle>
        </CardHeader>
        <CardContent>
          {sourcePerf.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b">
                    <th className="text-left py-2 font-medium">Kaynak</th>
                    <th className="text-right py-2 font-medium">İçerik</th>
                    <th className="text-right py-2 font-medium">Güven Skoru</th>
                  </tr>
                </thead>
                <tbody>
                  {sourcePerf.map((source, index) => (
                    <tr key={index} className="border-b last:border-0">
                      <td className="py-2">{source.source_name}</td>
                      <td className="text-right py-2">{source.items_count}</td>
                      <td className="text-right py-2">
                        <Badge variant={source.avg_trust >= 0.7 ? 'success' : 'warning'}>
                          {((source.avg_trust || 0) * 100).toFixed(0)}%
                        </Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">{t('common.noData')}</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default Analytics;
