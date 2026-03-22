import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { storyAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { toast } from '../hooks/use-toast';
import {
  Layers, RefreshCw, CheckCircle, XCircle, AlertTriangle,
  Clock, FileText, ChevronRight, Loader2, Play
} from 'lucide-react';

const Stories = () => {
  const { t } = useTranslation();
  const { currentWorkspace } = useAuth();
  const [clusters, setClusters] = useState([]);
  const [selectedCluster, setSelectedCluster] = useState(null);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    if (currentWorkspace) {
      fetchClusters();
    }
  }, [currentWorkspace]);

  const fetchClusters = async () => {
    setLoading(true);
    try {
      const response = await storyAPI.clusters(currentWorkspace);
      setClusters(response.data);
    } catch (error) {
      toast({ title: 'Hata', description: 'Kümeler yüklenemedi', variant: 'destructive' });
    } finally {
      setLoading(false);
    }
  };

  const handleRunClustering = async () => {
    setProcessing(true);
    try {
      const response = await storyAPI.runClustering(currentWorkspace);
      toast({ 
        title: 'Kümeleme Tamamlandı', 
        description: `${response.data.clusters_created} küme, ${response.data.items_clustered} içerik` 
      });
      fetchClusters();
    } catch (error) {
      toast({ title: 'Hata', description: 'Kümeleme başarısız', variant: 'destructive' });
    } finally {
      setProcessing(false);
    }
  };

  const handleRunVerification = async () => {
    setProcessing(true);
    try {
      const response = await storyAPI.runVerification(currentWorkspace);
      toast({ 
        title: 'Doğrulama Tamamlandı', 
        description: `Doğrulandı: ${response.data.verified}, Manuel: ${response.data.manual_review}` 
      });
      fetchClusters();
    } catch (error) {
      toast({ title: 'Hata', description: 'Doğrulama başarısız', variant: 'destructive' });
    } finally {
      setProcessing(false);
    }
  };

  const handleVerify = async (clusterId) => {
    try {
      const response = await storyAPI.verify(clusterId);
      toast({ 
        title: 'Doğrulama Yapıldı', 
        description: `Durum: ${response.data.status}` 
      });
      fetchClusters();
    } catch (error) {
      toast({ title: 'Hata', description: 'Doğrulama başarısız', variant: 'destructive' });
    }
  };

  const handleReview = async (clusterId, approved) => {
    try {
      await storyAPI.review(clusterId, { approved, notes: approved ? 'Onaylandı' : 'Reddedildi' });
      toast({ title: approved ? 'Onaylandı' : 'Reddedildi' });
      fetchClusters();
      setSelectedCluster(null);
    } catch (error) {
      toast({ title: 'Hata', description: 'İşlem başarısız', variant: 'destructive' });
    }
  };

  const getVerificationBadge = (status) => {
    const variants = {
      pending: { variant: 'secondary', icon: Clock },
      verified: { variant: 'success', icon: CheckCircle },
      unverified: { variant: 'warning', icon: AlertTriangle },
      manual_review: { variant: 'info', icon: FileText },
      rejected: { variant: 'destructive', icon: XCircle }
    };
    const config = variants[status] || variants.pending;
    return (
      <Badge variant={config.variant} className="gap-1">
        <config.icon className="h-3 w-3" />
        {t(`stories.verificationStatuses.${status}`) || status}
      </Badge>
    );
  };

  const getRiskBadge = (level) => {
    const variants = {
      low: 'success',
      medium: 'warning',
      high: 'destructive',
      critical: 'destructive'
    };
    return (
      <Badge variant={variants[level] || 'secondary'}>
        {t(`stories.riskLevels.${level}`) || level}
      </Badge>
    );
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{t('stories.title')}</h1>
          <p className="text-muted-foreground">Haber kümelerini inceleyin ve doğrulayın</p>
        </div>
        <div className="flex gap-2">
          <Button onClick={handleRunClustering} variant="outline" disabled={processing}>
            {processing ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Layers className="h-4 w-4 mr-2" />}
            {t('stories.runClustering')}
          </Button>
          <Button onClick={handleRunVerification} disabled={processing}>
            {processing ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <CheckCircle className="h-4 w-4 mr-2" />}
            {t('stories.runVerification')}
          </Button>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Clusters List */}
        <div className="lg:col-span-2 space-y-4">
          {loading ? (
            <div className="flex justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
            </div>
          ) : clusters.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center">
                <Layers className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                <p className="text-muted-foreground">{t('common.noData')}</p>
                <p className="text-sm text-muted-foreground mt-1">
                  Kaynaklardan içerik toplayın ve kümeleme çalıştırın
                </p>
              </CardContent>
            </Card>
          ) : (
            clusters.map((cluster) => (
              <Card 
                key={cluster.id} 
                className={`cursor-pointer transition-colors hover:border-primary ${
                  selectedCluster?.id === cluster.id ? 'border-primary' : ''
                }`}
                onClick={() => setSelectedCluster(cluster)}
              >
                <CardContent className="p-4">
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <h3 className="font-medium line-clamp-2">{cluster.title}</h3>
                      {cluster.summary && (
                        <p className="text-sm text-muted-foreground mt-1 line-clamp-2">
                          {cluster.summary}
                        </p>
                      )}
                      <div className="flex flex-wrap items-center gap-2 mt-3">
                        {getVerificationBadge(cluster.verification_status)}
                        {getRiskBadge(cluster.risk_level)}
                        <Badge variant="outline">
                          {t(`categories.${cluster.main_category}`) || cluster.main_category}
                        </Badge>
                        <span className="text-xs text-muted-foreground">
                          {cluster.item_count} kaynak
                        </span>
                      </div>
                    </div>
                    <div className="text-right flex-shrink-0">
                      <div className="text-sm">
                        <span className="text-muted-foreground">Güven: </span>
                        <span className="font-medium">{(cluster.trust_score * 100).toFixed(0)}%</span>
                      </div>
                      <div className="text-sm">
                        <span className="text-muted-foreground">Trend: </span>
                        <span className="font-medium">{(cluster.trend_score * 100).toFixed(0)}%</span>
                      </div>
                      <ChevronRight className="h-5 w-5 text-muted-foreground mt-2 ml-auto" />
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))
          )}
        </div>

        {/* Cluster Detail Panel */}
        <div>
          {selectedCluster ? (
            <Card className="sticky top-6">
              <CardHeader>
                <CardTitle className="text-lg">Küme Detayı</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <h3 className="font-medium">{selectedCluster.title}</h3>
                  {selectedCluster.summary && (
                    <p className="text-sm text-muted-foreground mt-2">
                      {selectedCluster.summary}
                    </p>
                  )}
                </div>
                
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Durum:</span>
                    {getVerificationBadge(selectedCluster.verification_status)}
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Risk:</span>
                    {getRiskBadge(selectedCluster.risk_level)}
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Kategori:</span>
                    <span>{t(`categories.${selectedCluster.main_category}`)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Kaynak:</span>
                    <span>{selectedCluster.item_count}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Güven:</span>
                    <span>{(selectedCluster.trust_score * 100).toFixed(0)}%</span>
                  </div>
                </div>

                {selectedCluster.keywords?.length > 0 && (
                  <div>
                    <p className="text-sm text-muted-foreground mb-2">Anahtar Kelimeler:</p>
                    <div className="flex flex-wrap gap-1">
                      {selectedCluster.keywords.slice(0, 5).map((kw, i) => (
                        <Badge key={i} variant="outline" className="text-xs">
                          {kw}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                <div className="pt-4 space-y-2">
                  {selectedCluster.verification_status === 'pending' && (
                    <Button 
                      className="w-full" 
                      onClick={() => handleVerify(selectedCluster.id)}
                    >
                      <CheckCircle className="h-4 w-4 mr-2" />
                      Doğrula
                    </Button>
                  )}
                  
                  {(selectedCluster.verification_status === 'manual_review' || 
                    selectedCluster.verification_status === 'pending') && (
                    <div className="grid grid-cols-2 gap-2">
                      <Button 
                        variant="outline"
                        onClick={() => handleReview(selectedCluster.id, true)}
                      >
                        <CheckCircle className="h-4 w-4 mr-2" />
                        Onayla
                      </Button>
                      <Button 
                        variant="destructive"
                        onClick={() => handleReview(selectedCluster.id, false)}
                      >
                        <XCircle className="h-4 w-4 mr-2" />
                        Reddet
                      </Button>
                    </div>
                  )}
                  
                  {selectedCluster.verification_status === 'verified' && (
                    <Button className="w-full" asChild>
                      <a href={`/content?cluster=${selectedCluster.id}`}>
                        <FileText className="h-4 w-4 mr-2" />
                        İçerik Üret
                      </a>
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="py-12 text-center">
                <Layers className="h-8 w-8 mx-auto text-muted-foreground mb-2" />
                <p className="text-sm text-muted-foreground">
                  Detay görüntülemek için bir küme seçin
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

export default Stories;
