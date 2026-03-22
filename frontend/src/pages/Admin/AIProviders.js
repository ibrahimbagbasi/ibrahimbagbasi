import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Brain, Check, X, Eye, EyeOff, TestTube, Loader2, Save, Plus, Star, TrendingUp } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Switch } from '../../components/ui/switch';
import { Badge } from '../../components/ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '../../components/ui/dialog';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { useToast } from '../../components/ui/use-toast';
import api from '../../services/api';

const PROVIDER_TYPES = [
  { value: 'research', label: '🔍 Araştırma', description: 'Haber analizi, özetleme, doğrulama' },
  { value: 'writing', label: '✍️ Yazma', description: 'İçerik üretimi, post oluşturma' },
  { value: 'image', label: '🎨 Görsel', description: 'AI görsel üretimi' },
  { value: 'audio', label: '🎙️ Ses', description: 'Seslendirme, TTS' }
];

const PROVIDER_FAMILIES = {
  hosted: [
    { value: 'openai', label: 'OpenAI', models: ['gpt-4o', 'gpt-4-turbo', 'gpt-3.5-turbo', 'dall-e-3'] },
    { value: 'google', label: 'Google (Gemini)', models: ['gemini-2.0-flash-exp', 'gemini-1.5-pro', 'imagen-3.0-generate-001'] },
    { value: 'anthropic', label: 'Anthropic (Claude)', models: ['claude-3-5-sonnet-20241022', 'claude-3-opus-20240229'] },
    { value: 'deepseek', label: 'DeepSeek', models: ['deepseek-chat', 'deepseek-coder'] },
    { value: 'openrouter', label: 'OpenRouter', models: ['openai/gpt-4', 'anthropic/claude-3.5-sonnet'] },
    { value: 'replicate', label: 'Replicate', models: ['stability-ai/sdxl', 'meta/llama-2-70b'] },
    { value: 'fal', label: 'Fal.ai', models: ['fal-ai/flux-pro', 'fal-ai/stable-diffusion'] },
    { value: 'elevenlabs', label: 'ElevenLabs', models: ['eleven_multilingual_v2', 'eleven_turbo_v2'] }
  ],
  selfHosted: [
    { value: 'ollama', label: 'Ollama', models: ['llama3.2', 'mistral', 'codellama'] },
    { value: 'vllm', label: 'vLLM', models: ['custom-model'] },
    { value: 'comfyui', label: 'ComfyUI', models: ['sdxl', 'flux'] },
    { value: 'custom', label: 'Custom Endpoint', models: ['custom'] }
  ]
};

export default function AIProviders() {
  const { t } = useTranslation();
  const { toast } = useToast();
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [showSecrets, setShowSecrets] = useState({});
  const [testingId, setTestingId] = useState(null);
  const [selectedType, setSelectedType] = useState('research');

  const [formData, setFormData] = useState({
    provider_type: 'research',
    provider_family: 'openai',
    provider_name: '',
    model_name: '',
    api_base_url: '',
    api_key: '',
    api_secret: '',
    provider_settings: {},
    timeout_seconds: 30,
    max_retries: 3,
    scope: 'system',
    is_active: true,
    is_default: false
  });

  useEffect(() => {
    fetchProviders();
  }, []);

  const fetchProviders = async () => {
    try {
      const response = await api.get('/api/admin/ai-providers');
      setProviders(response.data);
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: 'AI provider listesi yüklenemedi'
      });
    } finally {
      setLoading(false);
    }
  };

  const openNewProviderDialog = (type) => {
    setFormData({
      provider_type: type,
      provider_family: 'openai',
      provider_name: '',
      model_name: '',
      api_base_url: '',
      api_key: '',
      api_secret: '',
      provider_settings: {},
      timeout_seconds: 30,
      max_retries: 3,
      scope: 'system',
      is_active: true,
      is_default: false
    });
    setIsDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      setLoading(true);
      await api.post('/api/admin/ai-providers', formData);
      
      toast({
        title: '✅ Başarılı',
        description: 'AI provider kaydedildi'
      });
      
      setIsDialogOpen(false);
      fetchProviders();
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: error.response?.data?.detail || 'Kaydetme başarısız'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleTest = async (providerId) => {
    setTestingId(providerId);
    try {
      const response = await api.post(`/api/admin/ai-providers/${providerId}/test`);
      
      toast({
        title: response.data.success ? '✅ Test Başarılı' : '❌ Test Başarısız',
        description: response.data.message
      });
      
      fetchProviders();
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Test Hatası',
        description: error.response?.data?.detail || 'Test başarısız'
      });
    } finally {
      setTestingId(null);
    }
  };

  const handleToggle = async (providerId) => {
    try {
      await api.patch(`/api/admin/ai-providers/${providerId}/toggle`);
      toast({ title: '✅ Güncellendi' });
      fetchProviders();
    } catch (error) {
      toast({ variant: 'destructive', title: 'Hata', description: 'Durum değiştirilemedi' });
    }
  };

  const handleSetDefault = async (providerId) => {
    try {
      await api.patch(`/api/admin/ai-providers/${providerId}/set-default`);
      toast({ title: '✅ Default Provider Ayarlandı' });
      fetchProviders();
    } catch (error) {
      toast({ variant: 'destructive', title: 'Hata' });
    }
  };

  const getProvidersByType = (type) => {
    return providers.filter(p => p.provider_type === type);
  };

  const isHostedFamily = (family) => {
    return PROVIDER_FAMILIES.hosted.some(p => p.value === family);
  };

  if (loading && providers.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Provider Yönetimi</h1>
          <p className="text-muted-foreground mt-1">
            Yapay zeka modellerinizi yapılandırın ve yönetin
          </p>
        </div>
      </div>

      <Tabs value={selectedType} onValueChange={setSelectedType}>
        <TabsList className="grid w-full grid-cols-4">
          {PROVIDER_TYPES.map(type => (
            <TabsTrigger key={type.value} value={type.value}>
              {type.label}
            </TabsTrigger>
          ))}
        </TabsList>

        {PROVIDER_TYPES.map(type => (
          <TabsContent key={type.value} value={type.value} className="space-y-4">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>{type.label} Provider'lar</CardTitle>
                    <CardDescription>{type.description}</CardDescription>
                  </div>
                  <Button onClick={() => openNewProviderDialog(type.value)}>
                    <Plus className="w-4 h-4 mr-2" />
                    Yeni Provider Ekle
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {getProvidersByType(type.value).length === 0 ? (
                    <div className="text-center py-12 text-muted-foreground">
                      <Brain className="w-12 h-12 mx-auto mb-3 opacity-20" />
                      <p>Henüz {type.label} provider eklenmemiş</p>
                    </div>
                  ) : (
                    getProvidersByType(type.value).map(provider => (
                      <Card key={provider.id}>
                        <CardContent className="p-4">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-2 mb-2">
                                <h3 className="font-semibold">{provider.provider_name}</h3>
                                {provider.is_default && (
                                  <Badge variant="default">
                                    <Star className="w-3 h-3 mr-1" />
                                    Default
                                  </Badge>
                                )}
                                <Badge variant={provider.is_active ? 'default' : 'secondary'}>
                                  {provider.is_active ? 'Aktif' : 'Pasif'}
                                </Badge>
                                {provider.test_status === 'success' && (
                                  <Badge variant="outline" className="text-green-600">
                                    <Check className="w-3 h-3 mr-1" />
                                    Test OK
                                  </Badge>
                                )}
                              </div>
                              
                              <div className="text-sm text-muted-foreground space-y-1">
                                <p><span className="font-medium">Model:</span> {provider.model_name}</p>
                                <p><span className="font-medium">Family:</span> {provider.provider_family}</p>
                                {provider.api_base_url && (
                                  <p><span className="font-medium">Endpoint:</span> {provider.api_base_url}</p>
                                )}
                                <p>
                                  <span className="font-medium">API Key:</span>{' '}
                                  {provider.has_api_key ? '✅ Yapılandırılmış' : '❌ Eksik'}
                                </p>
                                {provider.total_requests > 0 && (
                                  <p>
                                    <span className="font-medium">Kullanım:</span>{' '}
                                    {provider.total_requests} istek ({provider.failed_requests} hata)
                                  </p>
                                )}
                              </div>
                            </div>

                            <div className="flex gap-2">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => handleTest(provider.id)}
                                disabled={testingId === provider.id}
                              >
                                {testingId === provider.id ? (
                                  <Loader2 className="w-4 h-4 animate-spin" />
                                ) : (
                                  <TestTube className="w-4 h-4" />
                                )}
                              </Button>
                              
                              {!provider.is_default && provider.is_active && (
                                <Button
                                  size="sm"
                                  variant="outline"
                                  onClick={() => handleSetDefault(provider.id)}
                                >
                                  <Star className="w-4 h-4" />
                                </Button>
                              )}
                              
                              <Switch
                                checked={provider.is_active}
                                onCheckedChange={() => handleToggle(provider.id)}
                              />
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        ))}
      </Tabs>

      {/* Add/Edit Provider Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Yeni AI Provider Ekle</DialogTitle>
            <DialogDescription>
              Hosted API servisi veya self-hosted model ekleyin
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-6 py-4">
            <Tabs defaultValue="hosted">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="hosted">Hosted API</TabsTrigger>
                <TabsTrigger value="selfhosted">Self-Hosted</TabsTrigger>
              </TabsList>

              {/* Hosted Providers */}
              <TabsContent value="hosted" className="space-y-4">
                <div className="space-y-2">
                  <Label>Provider Seç</Label>
                  <Select
                    value={formData.provider_family}
                    onValueChange={(value) => setFormData({...formData, provider_family: value})}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {PROVIDER_FAMILIES.hosted.map(p => (
                        <SelectItem key={p.value} value={p.value}>{p.label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Model Adı</Label>
                  <Input
                    value={formData.model_name}
                    onChange={(e) => setFormData({...formData, model_name: e.target.value})}
                    placeholder="Örn: gpt-4o, gemini-2.0-flash-exp"
                  />
                  <p className="text-xs text-muted-foreground">
                    Öneriler: {PROVIDER_FAMILIES.hosted.find(p => p.value === formData.provider_family)?.models.join(', ')}
                  </p>
                </div>

                <div className="space-y-2">
                  <Label>API Key *</Label>
                  <div className="relative">
                    <Input
                      type={showSecrets.api_key ? 'text' : 'password'}
                      value={formData.api_key}
                      onChange={(e) => setFormData({...formData, api_key: e.target.value})}
                      placeholder="API Key giriniz"
                    />
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      className="absolute right-1 top-1"
                      onClick={() => setShowSecrets({...showSecrets, api_key: !showSecrets.api_key})}
                    >
                      {showSecrets.api_key ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </Button>
                  </div>
                </div>
              </TabsContent>

              {/* Self-Hosted Providers */}
              <TabsContent value="selfhosted" className="space-y-4">
                <div className="space-y-2">
                  <Label>Provider Tipi</Label>
                  <Select
                    value={formData.provider_family}
                    onValueChange={(value) => setFormData({...formData, provider_family: value})}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {PROVIDER_FAMILIES.selfHosted.map(p => (
                        <SelectItem key={p.value} value={p.value}>{p.label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>API Base URL *</Label>
                  <Input
                    value={formData.api_base_url}
                    onChange={(e) => setFormData({...formData, api_base_url: e.target.value})}
                    placeholder="http://localhost:11434 (Ollama), http://your-vllm:8000"
                  />
                  <p className="text-xs text-muted-foreground">
                    OpenAI-compatible endpoint URL'i
                  </p>
                </div>

                <div className="space-y-2">
                  <Label>Model Adı *</Label>
                  <Input
                    value={formData.model_name}
                    onChange={(e) => setFormData({...formData, model_name: e.target.value})}
                    placeholder="Örn: llama3.2, mistral, codellama"
                  />
                </div>

                <div className="space-y-2">
                  <Label>API Key (opsiyonel)</Label>
                  <Input
                    type="password"
                    value={formData.api_key}
                    onChange={(e) => setFormData({...formData, api_key: e.target.value})}
                    placeholder="Gerekirse API key girin"
                  />
                </div>
              </TabsContent>
            </Tabs>

            {/* Common Fields */}
            <div className="space-y-4 border-t pt-4">
              <div className="space-y-2">
                <Label>Provider Adı *</Label>
                <Input
                  value={formData.provider_name}
                  onChange={(e) => setFormData({...formData, provider_name: e.target.value})}
                  placeholder="Örn: Üretim GPT-4, Yerel Llama 3.2"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Timeout (saniye)</Label>
                  <Input
                    type="number"
                    value={formData.timeout_seconds}
                    onChange={(e) => setFormData({...formData, timeout_seconds: parseInt(e.target.value)})}
                  />
                </div>

                <div className="space-y-2">
                  <Label>Max Retry</Label>
                  <Input
                    type="number"
                    value={formData.max_retries}
                    onChange={(e) => setFormData({...formData, max_retries: parseInt(e.target.value)})}
                  />
                </div>
              </div>

              <div className="flex items-center justify-between">
                <Label>Aktif</Label>
                <Switch
                  checked={formData.is_active}
                  onCheckedChange={(checked) => setFormData({...formData, is_active: checked})}
                />
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>Default Provider Yap</Label>
                  <p className="text-xs text-muted-foreground">Bu tip için varsayılan provider</p>
                </div>
                <Switch
                  checked={formData.is_default}
                  onCheckedChange={(checked) => setFormData({...formData, is_default: checked})}
                />
              </div>
            </div>

            <div className="flex gap-3 pt-4">
              <Button onClick={handleSave} className="flex-1">
                <Save className="w-4 h-4 mr-2" />
                Kaydet
              </Button>
              <Button variant="outline" onClick={() => setIsDialogOpen(false)}>
                İptal
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
