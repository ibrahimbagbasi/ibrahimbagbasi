import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { analyticsAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { BarChart3, TrendingUp, Rss, FileText, RefreshCw, Loader2 } from 'lucide-react';

// Helper functions for data transformation
const calculateBarWidth = (count, maxCount) => {
  if (!maxCount || maxCount === 0) return 0;
  const percentage = (count / maxCount) * 100;
  return Math.min(100, percentage);
};

const formatTrustScore = (score) => {
  const numScore = score || 0;
  return (numScore * 100).toFixed(0);
};

// Stat Card Component
const StatCard = ({ icon: Icon, value, label, bgColor, textColor }) => (
  <Card>
    <CardContent className="p-4">
      <div className="flex items-center gap-3">
        <div className={`p-2 rounded-lg ${bgColor}`}>
          <Icon className={`h-5 w-5 ${textColor}`} />
        </div>
        <div>
          <p className="text-2xl font-bold">{value}</p>
          <p className="text-xs text-muted-foreground">{label}</p>
        </div>
      </div>
    </CardContent>
  </Card>
);

// Keyword Item Component
const KeywordItem = ({ item, index, maxCount }) => {
  const barWidth = calculateBarWidth(item.count, maxCount);
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-2">
        <span className="text-sm font-medium w-6">{index + 1}.</span>
        <Badge variant="outline">{item._id}</Badge>
      </div>
      <div className="flex items-center gap-4">
        <span className="text-sm text-muted-foreground">{item.count} haber</span>
        <div className="w-16 h-2 bg-muted rounded-full overflow-hidden">
          <div className="h-full bg-primary rounded-full" style={{ width: `${barWidth}%` }} />
        </div>
      </div>
    </div>
  );
};

// Category Item Component  
const CategoryItem = ({ item }) => {
  const trustScore = formatTrustScore(item.avg_trust_score);
  return (
    <div className="flex items-center justify-between">
      <span className="text-sm">{item._id}</span>
      <div className="flex items-center gap-4">
        <span className="text-sm text-muted-foreground">{item.count} haber</span>
        <span className="text-sm font-medium">Güven: {trustScore}%</span>
      </div>
    </div>
  );
};

// Source Row Component
const SourceRow = ({ source }) => {
  const trustScore = formatTrustScore(source.avg_trust);
  const variant = source.avg_trust >= 0.7 ? 'success' : 'warning';
  return (
    <tr className="border-b last:border-0">
      <td className="py-2">{source.source_name}</td>
      <td className="text-right py-2">{source.items_count}</td>
      <td className="text-right py-2">
        <Badge variant={variant}>{trustScore}%</Badge>
      </td>
    </tr>
  );
};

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

  // Extract values safely
  const sourcesActive = dashboard?.sources_active || 0;
  const itemsIngested = dashboard?.items_ingested || 0;
  const clustersCreated = dashboard?.clusters_created || 0;
  const postsPublished = dashboard?.posts_published || 0;

  // Get keywords and categories
  const topKeywords = trends?.top_keywords || [];
  const categoryTrends = trends?.category_trends || [];
  const maxKeywordCount = topKeywords.length > 0 ? topKeywords[0].count : 0;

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
        <StatCard icon={Rss} value={sourcesActive} label="Aktif Kaynak" bgColor="bg-blue-500/10" textColor="text-blue-500" />
        <StatCard icon={FileText} value={itemsIngested} label="Toplanan İçerik" bgColor="bg-green-500/10" textColor="text-green-500" />
        <StatCard icon={BarChart3} value={clustersCreated} label="Haber Kümesi" bgColor="bg-purple-500/10" textColor="text-purple-500" />
        <StatCard icon={TrendingUp} value={postsPublished} label="Yayınlanan" bgColor="bg-orange-500/10" textColor="text-orange-500" />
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
            {topKeywords.length > 0 ? (
              <div className="space-y-3">
                {topKeywords.slice(0, 10).map((item, index) => (
                  <KeywordItem key={item._id || index} item={item} index={index} maxCount={maxKeywordCount} />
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
            {categoryTrends.length > 0 ? (
              <div className="space-y-3">
                {categoryTrends.map((item, index) => (
                  <CategoryItem key={item._id || index} item={item} />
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
                    <SourceRow key={source._id || index} source={source} />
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
