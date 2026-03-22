import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { sourceAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Badge } from '../components/ui/badge';
import { toast } from '../hooks/use-toast';
import {
  Plus, RefreshCw, Rss, Globe, Trash2, Play, Edit,
  CheckCircle, XCircle, Loader2
} from 'lucide-react';

const Sources = () => {
  const { t } = useTranslation();
  const { currentWorkspace } = useAuth();
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [ingesting, setIngesting] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    source_type: 'rss',
    url: '',
    language: 'tr',
    region: 'TR',
    trust_score: 0.7,
    keywords: '',
    fetch_interval_minutes: 15
  });

  useEffect(() => {
    if (currentWorkspace) {
      fetchSources();
    }
  }, [currentWorkspace]);

  const fetchSources = async () => {
    setLoading(true);
    try {
      const response = await sourceAPI.list(currentWorkspace);
      setSources(response.data);
    } catch (error) {
      toast({ title: 'Hata', description: 'Kaynaklar yüklenemedi', variant: 'destructive' });
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = {
        ...formData,
        workspace_id: currentWorkspace,
        keywords: formData.keywords.split(',').map(k => k.trim()).filter(k => k),
        categories: []
      };
      await sourceAPI.create(data);
      toast({ title: 'Başarılı', description: 'Kaynak eklendi' });
      setShowForm(false);
      setFormData({
        name: '',
        source_type: 'rss',
        url: '',
        language: 'tr',
        region: 'TR',
        trust_score: 0.7,
        keywords: '',
        fetch_interval_minutes: 15
      });
      fetchSources();
    } catch (error) {
      toast({ title: 'Hata', description: error.response?.data?.detail || 'Kaynak eklenemedi', variant: 'destructive' });
    }
  };

  const handleFetch = async (sourceId) => {
    try {
      const response = await sourceAPI.fetch(sourceId);
      toast({ 
        title: 'Başarılı', 
        description: `${response.data.items_fetched} içerik toplandı` 
      });
      fetchSources();
    } catch (error) {
      toast({ title: 'Hata', description: 'Toplama başarısız', variant: 'destructive' });
    }
  };

  const handleDelete = async (sourceId) => {
    if (!window.confirm('Bu kaynağı silmek istediğinize emin misiniz?')) return;
    try {
      await sourceAPI.delete(sourceId);
      toast({ title: 'Başarılı', description: 'Kaynak silindi' });
      fetchSources();
    } catch (error) {
      toast({ title: 'Hata', description: 'Kaynak silinemedi', variant: 'destructive' });
    }
  };

  const handleRunIngestion = async () => {
    setIngesting(true);
    try {
      const response = await sourceAPI.runIngestion(currentWorkspace);
      toast({ 
        title: 'İçerik Toplama Tamamlandı', 
        description: `${response.data.sources_processed} kaynak, ${response.data.items_ingested} içerik` 
      });
      fetchSources();
    } catch (error) {
      toast({ title: 'Hata', description: 'Toplama başarısız', variant: 'destructive' });
    } finally {
      setIngesting(false);
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'google_news': return <Globe className="h-4 w-4" />;
      default: return <Rss className="h-4 w-4" />;
    }
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{t('sources.title')}</h1>
          <p className="text-muted-foreground">RSS ve haber kaynaklarınızı yönetin</p>
        </div>
        <div className="flex gap-2">
          <Button onClick={handleRunIngestion} variant="outline" disabled={ingesting}>
            {ingesting ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Play className="h-4 w-4 mr-2" />}
            {t('sources.runIngestion')}
          </Button>
          <Button onClick={() => setShowForm(!showForm)}>
            <Plus className="h-4 w-4 mr-2" />
            {t('sources.addSource')}
          </Button>
        </div>
      </div>

      {/* Add Source Form */}
      {showForm && (
        <Card className="border-primary">
          <CardHeader>
            <CardTitle>{t('sources.addSource')}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('sources.name')}</label>
                  <Input
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="Kaynak adı"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('sources.type')}</label>
                  <select
                    value={formData.source_type}
                    onChange={(e) => setFormData({ ...formData, source_type: e.target.value })}
                    className="w-full h-10 rounded-md border border-input bg-background px-3"
                  >
                    <option value="rss">{t('sources.types.rss')}</option>
                    <option value="google_news">{t('sources.types.google_news')}</option>
                  </select>
                </div>
                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">{t('sources.url')}</label>
                  <Input
                    value={formData.url}
                    onChange={(e) => setFormData({ ...formData, url: e.target.value })}
                    placeholder="https://example.com/rss"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('sources.language')}</label>
                  <select
                    value={formData.language}
                    onChange={(e) => setFormData({ ...formData, language: e.target.value })}
                    className="w-full h-10 rounded-md border border-input bg-background px-3"
                  >
                    <option value="tr">Türkçe</option>
                    <option value="en">English</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('sources.trustScore')}</label>
                  <Input
                    type="number"
                    min="0"
                    max="1"
                    step="0.1"
                    value={formData.trust_score}
                    onChange={(e) => setFormData({ ...formData, trust_score: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">{t('sources.keywords')}</label>
                  <Input
                    value={formData.keywords}
                    onChange={(e) => setFormData({ ...formData, keywords: e.target.value })}
                    placeholder="teknoloji, yapay zeka, inovasyon (virgülle ayırın)"
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setShowForm(false)}>
                  {t('common.cancel')}
                </Button>
                <Button type="submit">
                  {t('common.save')}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Sources List */}
      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
        </div>
      ) : sources.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <Rss className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
            <p className="text-muted-foreground">{t('common.noData')}</p>
            <p className="text-sm text-muted-foreground mt-1">Kaynak ekleyerek başlayın</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {sources.map((source) => (
            <Card key={source.id}>
              <CardContent className="p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className={`p-2 rounded-lg ${source.is_active ? 'bg-green-500/10' : 'bg-muted'}`}>
                      {getTypeIcon(source.source_type)}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="font-medium">{source.name}</h3>
                        {source.is_active ? (
                          <CheckCircle className="h-4 w-4 text-green-500" />
                        ) : (
                          <XCircle className="h-4 w-4 text-muted-foreground" />
                        )}
                      </div>
                      <p className="text-sm text-muted-foreground truncate max-w-md">
                        {source.url}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-right text-sm">
                      <p className="text-muted-foreground">
                        {source.items_fetched_total} içerik
                      </p>
                      <p className="text-xs text-muted-foreground">
                        Güven: {(source.trust_score * 100).toFixed(0)}%
                      </p>
                    </div>
                    <Badge variant={source.source_type === 'google_news' ? 'info' : 'secondary'}>
                      {t(`sources.types.${source.source_type}`)}
                    </Badge>
                    <div className="flex gap-1">
                      <Button size="icon" variant="ghost" onClick={() => handleFetch(source.id)}>
                        <RefreshCw className="h-4 w-4" />
                      </Button>
                      <Button size="icon" variant="ghost" className="text-destructive" onClick={() => handleDelete(source.id)}>
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};

export default Sources;
