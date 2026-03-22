import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Zap, Save, Loader2, Plus, X, ChevronDown } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Badge } from '../../components/ui/badge';
import { useToast } from '../../components/ui/use-toast';
import { Separator } from '../../components/ui/separator';
import { Label } from '../../components/ui/label';
import api from '../../services/api';

const TASK_CATEGORIES = {
  research: {
    label: '🔍 Araştırma Görevleri',
    tasks: [
      { value: 'news_research', label: 'Haber Araştırma', desc: 'Kaynaklardan haber toplama' },
      { value: 'summarization', label: 'Özetleme', desc: 'İçerik özetleme' },
      { value: 'verification', label: 'Doğrulama', desc: 'Fact-checking ve doğrulama' },
      { value: 'signal_analysis', label: 'Sinyal Analizi', desc: 'Trend ve sinyal tespiti' },
      { value: 'rewriting', label: 'Yeniden Yazma', desc: 'İçerik rewording' }
    ]
  },
  writing: {
    label: '✍️ Yazma Görevleri',
    tasks: [
      { value: 'x_post_generation', label: 'X Post Üretimi', desc: 'Tweet/post oluşturma' },
      { value: 'x_thread_generation', label: 'X Thread Üretimi', desc: 'Thread oluşturma' },
      { value: 'instagram_caption', label: 'Instagram Caption', desc: 'IG post yazma' },
      { value: 'facebook_post', label: 'Facebook Post', desc: 'FB post oluşturma' },
      { value: 'tiktok_script', label: 'TikTok Script', desc: 'TikTok senaryo yazma' },
      { value: 'title_generation', label: 'Başlık Üretimi', desc: 'Catchy title oluşturma' },
      { value: 'hashtag_generation', label: 'Hashtag Üretimi', desc: 'Hashtag önerileri' }
    ]
  },
  image: {
    label: '🎨 Görsel Görevleri',
    tasks: [
      { value: 'news_image', label: 'Haber Görseli', desc: 'Haber için AI görsel' },
      { value: 'thumbnail', label: 'Thumbnail', desc: 'Video/içerik thumbnail' },
      { value: 'social_media_image', label: 'Sosyal Medya Görseli', desc: 'Platform-specific görsel' }
    ]
  },
  audio: {
    label: '🎙️ Ses Görevleri',
    tasks: [
      { value: 'voiceover', label: 'Voiceover', desc: 'Uzun içerik seslendirme' },
      { value: 'tts', label: 'TTS (Kısa)', desc: 'Kısa mesaj seslendirme' }
    ]
  }
};

export default function TaskAssignments() {
  const { toast } = useToast();
  const [loading, setLoading] = useState(true);
  const [mappings, setMappings] = useState([]);
  const [providers, setProviders] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('research');
  const [editingTask, setEditingTask] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [mappingsRes, providersRes] = await Promise.all([
        api.get('/api/admin/ai-providers/mappings'),
        api.get('/api/admin/ai-providers')
      ]);
      
      setMappings(mappingsRes.data);
      setProviders(providersRes.data.filter(p => p.is_active));
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: 'Veriler yüklenemedi'
      });
    } finally {
      setLoading(false);
    }
  };

  const getProvidersByType = (categoryType) => {
    return providers.filter(p => p.provider_type === categoryType);
  };

  const getMappingForTask = (taskType) => {
    return mappings.find(m => m.task_type === taskType);
  };

  const handleSaveMapping = async (taskType, providerId) => {
    setSaving(true);
    try {
      await api.post('/api/admin/ai-providers/mappings', {
        task_type: taskType,
        primary_provider_id: providerId,
        scope: 'system',
        is_active: true
      });
      
      toast({
        title: '✅ Kaydedildi',
        description: 'Task assignment güncellendi'
      });
      
      fetchData();
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: error.response?.data?.detail || 'Kaydetme başarısız'
      });
    } finally {
      setSaving(false);
      setEditingTask(null);
    }
  };

  const handleClearMapping = async (taskType) => {
    const mapping = getMappingForTask(taskType);
    if (!mapping) return;

    try {
      await api.delete(`/api/admin/ai-providers/mappings/${mapping.id}`);
      toast({ title: '✅ Temizlendi' });
      fetchData();
    } catch (error) {
      toast({ variant: 'destructive', title: 'Hata' });
    }
  };

  const getProviderName = (providerId) => {
    const provider = providers.find(p => p.id === providerId);
    return provider ? `${provider.provider_name} (${provider.model_name})` : 'Bilinmeyen';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Görev Atamaları</h1>
        <p className="text-muted-foreground mt-1">
          Her AI görevini belirli bir provider'a atayın
        </p>
      </div>

      {/* Category Selection */}
      <div className="grid grid-cols-4 gap-4">
        {Object.entries(TASK_CATEGORIES).map(([key, category]) => (
          <Card 
            key={key}
            className={`cursor-pointer transition-all ${selectedCategory === key ? 'ring-2 ring-primary' : 'hover:bg-accent'}`}
            onClick={() => setSelectedCategory(key)}
          >
            <CardContent className="p-4 text-center">
              <h3 className="font-semibold text-sm">{category.label}</h3>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Task List for Selected Category */}
      <Card>
        <CardHeader>
          <CardTitle>{TASK_CATEGORIES[selectedCategory].label}</CardTitle>
          <CardDescription>
            {getProvidersByType(selectedCategory).length} aktif provider mevcut
          </CardDescription>
        </CardHeader>
        <CardContent>
          {getProvidersByType(selectedCategory).length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <Zap className="w-12 h-12 mx-auto mb-3 opacity-20" />
              <p>Bu kategori için henüz aktif provider yok</p>
              <p className="text-sm mt-2">AI Provider sayfasından ekleyebilirsiniz</p>
            </div>
          ) : (
            <div className="space-y-3">
              {TASK_CATEGORIES[selectedCategory].tasks.map(task => {
                const mapping = getMappingForTask(task.value);
                const isEditing = editingTask === task.value;

                return (
                  <Card key={task.value} className="bg-accent/50">
                    <CardContent className="p-4">
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <h4 className="font-semibold">{task.label}</h4>
                            {mapping && (
                              <Badge variant="default" className="text-xs">
                                <Zap className="w-3 h-3 mr-1" />
                                Atanmış
                              </Badge>
                            )}
                          </div>
                          <p className="text-xs text-muted-foreground mb-2">{task.desc}</p>
                          
                          {!isEditing && mapping ? (
                            <div className="flex items-center gap-2">
                              <Badge variant="outline" className="text-xs">
                                {getProviderName(mapping.primary_provider_id)}
                              </Badge>
                              <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => setEditingTask(task.value)}
                              >
                                Değiştir
                              </Button>
                              <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => handleClearMapping(task.value)}
                              >
                                <X className="w-3 h-3" />
                              </Button>
                            </div>
                          ) : !isEditing && !mapping ? (
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => setEditingTask(task.value)}
                            >
                              <Plus className="w-3 h-3 mr-1" />
                              Provider Ata
                            </Button>
                          ) : null}
                        </div>

                        {isEditing && (
                          <div className="flex items-center gap-2 ml-4">
                            <Select
                              defaultValue={mapping?.primary_provider_id}
                              onValueChange={(value) => handleSaveMapping(task.value, value)}
                            >
                              <SelectTrigger className="w-[300px]">
                                <SelectValue placeholder="Provider seç" />
                              </SelectTrigger>
                              <SelectContent>
                                {getProvidersByType(selectedCategory).map(provider => (
                                  <SelectItem key={provider.id} value={provider.id}>
                                    {provider.provider_name} ({provider.model_name})
                                    {provider.is_default && ' ⭐'}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() => setEditingTask(null)}
                              disabled={saving}
                            >
                              İptal
                            </Button>
                          </div>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Summary */}
      <Card className="bg-accent">
        <CardContent className="p-4">
          <div className="text-sm space-y-2">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Toplam Görev:</span>
              <span className="font-medium">
                {Object.values(TASK_CATEGORIES).reduce((sum, cat) => sum + cat.tasks.length, 0)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Atanmış:</span>
              <span className="font-medium text-green-600">{mappings.length}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Atanmamış:</span>
              <span className="font-medium text-orange-600">
                {Object.values(TASK_CATEGORIES).reduce((sum, cat) => sum + cat.tasks.length, 0) - mappings.length}
              </span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
