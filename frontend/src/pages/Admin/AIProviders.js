import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Brain, Check, X, Eye, EyeOff, TestTube, Loader2, Save, Plus, Star, RefreshCw, Search, Zap, Cloud, Server, AlertCircle, CheckCircle2 } from 'lucide-react';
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
import { Separator } from '../../components/ui/separator';
import api from '../../services/api';

const PROVIDER_TYPES = [
  { value: 'research', label: '🔍 Araştırma', description: 'Haber analizi, özetleme, doğrulama' },
  { value: 'writing', label: '✍️ Yazma', description: 'İçerik üretimi, post oluşturma' },
  { value: 'image', label: '🎨 Görsel', description: 'AI görsel üretimi' },
  { value: 'audio', label: '🎙️ Ses', description: 'Seslendirme, TTS' }
];

export default function AIProviders() {
  const { t } = useTranslation();
  const { toast } = useToast();
  
  // State
  const [providers, setProviders] = useState([]);
  const [providerCatalog, setProviderCatalog] = useState({});
  const [loading, setLoading] = useState(true);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [showSecrets, setShowSecrets] = useState({});
  const [testingId, setTestingId] = useState(null);
  const [selectedType, setSelectedType] = useState('research');
  
  // Wizard state
  const [wizardStep, setWizardStep] = useState(1); // 1: Provider Select, 2: Credentials, 3: Test & Fetch, 4: Model Select, 5: Finalize
  const [deploymentType, setDeploymentType] = useState('hosted'); // hosted | selfhosted
  const [connectionTested, setConnectionTested] = useState(false);
  const [testResult, setTestResult] = useState(null);
  const [fetchingModels, setFetchingModels] = useState(false);
  const [availableModels, setAvailableModels] = useState([]);
  const [modelSource, setModelSource] = useState(null); // 'live' | 'catalog'
  const [modelSearchTerm, setModelSearchTerm] = useState('');
  const [editingProviderId, setEditingProviderId] = useState(null);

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
    fetchProviderCatalog();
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

  const fetchProviderCatalog = async () => {
    try {
      const response = await api.get('/api/admin/ai-providers/catalog');
      setProviderCatalog(response.data);
    } catch (error) {
      console.error('Catalog fetch error:', error);
    }
  };

  const openNewProviderDialog = (type) => {
    resetWizard();
    setFormData({
      ...formData,
      provider_type: type,
      provider_family: 'openai',
      provider_name: '',
      model_name: '',
      api_base_url: '',
      api_key: '',
      api_secret: ''
    });
    setIsDialogOpen(true);
  };

  const resetWizard = () => {
    setWizardStep(1);
    setDeploymentType('hosted');
    setConnectionTested(false);
    setTestResult(null);
    setAvailableModels([]);
    setModelSource(null);
    setModelSearchTerm('');
    setEditingProviderId(null);
  };

  const getHostedProviders = () => {
    return Object.entries(providerCatalog)
      .filter(([key, info]) => !info.is_self_hosted)
      .map(([key, info]) => ({ value: key, label: `${info.logo} ${info.display_name}` }));
  };

  const getSelfHostedProviders = () => {
    return Object.entries(providerCatalog)
      .filter(([key, info]) => info.is_self_hosted)
      .map(([key, info]) => ({ value: key, label: `${info.logo} ${info.display_name}` }));
  };

  const getCurrentProviderInfo = () => {
    return providerCatalog[formData.provider_family] || {};
  };

  const handleProviderFamilyChange = (family) => {
    const providerInfo = providerCatalog[family] || {};
    setFormData({
      ...formData,
      provider_family: family,
      api_base_url: providerInfo.default_base_url || '',
      api_key: '',
      api_secret: '',
      model_name: ''
    });
    setConnectionTested(false);
    setTestResult(null);
    setAvailableModels([]);
  };

  const handleTestConnection = async () => {
    const providerInfo = getCurrentProviderInfo();
    
    // Validation
    if (providerInfo.requires_api_key && !formData.api_key) {
      toast({
        variant: 'destructive',
        title: 'Eksik Bilgi',
        description: 'API Key gerekli'
      });
      return;
    }

    if (providerInfo.is_self_hosted && !formData.api_base_url) {
      toast({
        variant: 'destructive',
        title: 'Eksik Bilgi',
        description: 'API Base URL gerekli'
      });
      return;
    }

    setTestingId('connection');
    setTestResult(null);

    try {
      // Create temporary provider for testing
      const testPayload = {
        provider_type: formData.provider_type,
        provider_family: formData.provider_family,
        provider_name: `__temp_test_${Date.now()}`,
        model_name: formData.model_name || 'test-model',
        api_base_url: formData.api_base_url,
        api_key: formData.api_key,
        api_secret: formData.api_secret,
        scope: 'system',
        is_active: false
      };

      const createResponse = await api.post('/api/admin/ai-providers', testPayload);
      const tempProviderId = createResponse.data.id;
      setEditingProviderId(tempProviderId);

      // Test connection
      toast({
        title: '🔍 Bağlantı test ediliyor...',
        description: 'Provider credentials doğrulanıyor'
      });

      const testResponse = await api.post(`/api/admin/ai-providers/${tempProviderId}/test`);
      setTestResult(testResponse.data);
      setConnectionTested(true);

      if (testResponse.data.success) {
        toast({
          title: '✅ Bağlantı Başarılı',
          description: 'Model listesi yükleniyor...'
        });

        // Auto-fetch models after successful test
        if (providerInfo.supports_model_fetch) {
          await handleFetchModels(tempProviderId);
        } else {
          await loadCatalogModels();
        }
      } else {
        toast({
          variant: 'destructive',
          title: '❌ Bağlantı Başarısız',
          description: testResponse.data.message
        });
        
        // Still allow catalog fallback
        await loadCatalogModels();
      }

    } catch (error) {
      setTestResult({ success: false, message: error.response?.data?.detail || 'Test başarısız' });
      setConnectionTested(true);
      
      toast({
        variant: 'destructive',
        title: 'Test Hatası',
        description: error.response?.data?.detail || 'Bağlantı test edilemedi'
      });
      
      // Fallback to catalog
      await loadCatalogModels();
    } finally {
      setTestingId(null);
    }
  };

  const handleFetchModels = async (providerId) => {
    setFetchingModels(true);
    try {
      const response = await api.post(`/api/admin/ai-providers/${providerId}/fetch-models`);
      
      if (response.data.success) {
        setAvailableModels(response.data.models);
        setModelSource(response.data.source);
        
        toast({
          title: response.data.source === 'live' ? '🎉 Live Models Yüklendi' : '📚 Catalog Models Yüklendi',
          description: response.data.message
        });

        // Auto-advance to model selection
        setWizardStep(4);
      } else {
        // Fallback to catalog
        await loadCatalogModels();
      }
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Model Fetch Hatası',
        description: error.response?.data?.detail || 'Model listesi alınamadı'
      });
      // Fallback to catalog
      await loadCatalogModels();
    } finally {
      setFetchingModels(false);
    }
  };

  const loadCatalogModels = async () => {
    try {
      const response = await api.get(
        `/api/admin/ai-providers/catalog/${formData.provider_family}/models`,
        { params: { provider_type: formData.provider_type } }
      );
      
      if (response.data.success && response.data.models.length > 0) {
        setAvailableModels(response.data.models);
        setModelSource('catalog');
        setWizardStep(4);
        
        toast({
          title: '📚 Catalog Models Yüklendi',
          description: response.data.message
        });
      } else {
        // No models in catalog - user must provide model ID manually
        setAvailableModels([]);
        setModelSource('manual');
        setWizardStep(4); // Still go to step 4 but with empty list
        
        toast({
          title: 'ℹ️ Manuel Model ID Gerekli',
          description: getCurrentProviderInfo().is_self_hosted 
            ? 'Self-hosted provider için model ID\'yi manuel girmeniz gerekiyor'
            : 'Bu provider için curated model listesi mevcut değil'
        });
      }
    } catch (error) {
      console.error('Catalog load error:', error);
      setAvailableModels([]);
      setModelSource('manual');
      setWizardStep(4);
      
      toast({
        variant: 'destructive',
        title: 'Catalog Yüklenemedi',
        description: 'Manuel model ID girebilirsiniz'
      });
    }
  };

  const handleModelSelect = (modelId) => {
    const selectedModel = availableModels.find(m => m.model_id === modelId);
    
    if (selectedModel) {
      setFormData({
        ...formData,
        model_name: selectedModel.model_id,
        provider_name: formData.provider_name || `${getCurrentProviderInfo().display_name} - ${selectedModel.display_name}`
      });
      
      // Auto-advance to finalize
      setWizardStep(5);
    }
  };

  const handleSave = async () => {
    if (!formData.provider_name) {
      toast({
        variant: 'destructive',
        title: 'Eksik Bilgi',
        description: 'Provider adı gerekli'
      });
      return;
    }

    if (!formData.model_name) {
      toast({
        variant: 'destructive',
        title: 'Eksik Bilgi',
        description: 'Model seçimi gerekli'
      });
      return;
    }

    try {
      setLoading(true);

      // Delete temp test provider if exists
      if (editingProviderId && formData.provider_name.startsWith('__temp_test_')) {
        await api.delete(`/api/admin/ai-providers/${editingProviderId}`);
      }

      // Create real provider
      await api.post('/api/admin/ai-providers', {
        ...formData,
        provider_name: formData.provider_name.replace(/^__temp_test_\d+$/, formData.provider_name)
      });
      
      toast({
        title: '✅ Başarılı',
        description: 'AI provider kaydedildi'
      });
      
      setIsDialogOpen(false);
      resetWizard();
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

  const handleRefreshModels = async (providerId) => {
    setTestingId(providerId);
    try {
      const response = await api.post(`/api/admin/ai-providers/${providerId}/fetch-models`);
      
      if (response.data.success) {
        toast({
          title: response.data.source === 'live' ? '🎉 Live Models Yüklendi' : '📚 Catalog Kullanıldı',
          description: `${response.data.models.length} model bulundu`
        });
      } else {
        toast({
          variant: 'destructive',
          title: 'Model Fetch Başarısız',
          description: response.data.message
        });
      }
      
      fetchProviders();
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: error.response?.data?.detail || 'Model listesi yüklenemedi'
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

  const handleDelete = async (providerId) => {
    if (!window.confirm('Bu provider\'ı silmek istediğinizden emin misiniz?')) return;
    
    try {
      await api.delete(`/api/admin/ai-providers/${providerId}`);
      toast({ title: '✅ Silindi' });
      fetchProviders();
    } catch (error) {
      toast({ variant: 'destructive', title: 'Hata' });
    }
  };

  const getProvidersByType = (type) => {
    return providers.filter(p => p.provider_type === type);
  };

  const getFilteredModels = () => {
    if (!modelSearchTerm) return availableModels;
    
    const term = modelSearchTerm.toLowerCase();
    return availableModels.filter(model => 
      model.model_id.toLowerCase().includes(term) ||
      model.display_name.toLowerCase().includes(term)
    );
  };

  const renderCapabilityBadge = (capability) => {
    const icons = {
      'text_generation': '📝',
      'reasoning': '🧠',
      'code_generation': '💻',
      'image_generation': '🎨',
      'image_understanding': '👁️',
      'audio_generation': '🎙️',
      'audio_transcription': '📻',
      'video_generation': '🎬',
      'embeddings': '🔢'
    };
    
    const labels = {
      'text_generation': 'Text',
      'reasoning': 'Reasoning',
      'code_generation': 'Code',
      'image_generation': 'Image',
      'image_understanding': 'Vision',
      'audio_generation': 'Audio',
      'audio_transcription': 'STT',
      'video_generation': 'Video',
      'embeddings': 'Embeddings'
    };

    return (
      <Badge variant="outline" className="text-xs">
        {icons[capability]} {labels[capability]}
      </Badge>
    );
  };

  const renderCostTierBadge = (tier) => {
    const colors = {
      'free': 'bg-green-100 text-green-700',
      'low': 'bg-blue-100 text-blue-700',
      'standard': 'bg-gray-100 text-gray-700',
      'high': 'bg-orange-100 text-orange-700',
      'premium': 'bg-purple-100 text-purple-700'
    };

    return (
      <Badge className={`text-xs ${colors[tier]}`}>
        {tier.toUpperCase()}
      </Badge>
    );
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
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Provider Yönetimi</h1>
          <p className="text-muted-foreground mt-1">
            Yapay zeka modellerinizi yapılandırın ve yönetin
          </p>
        </div>
      </div>

      {/* Provider Type Tabs */}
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
                                    <Star className="w-3 h-3 mr-1 fill-current" />
                                    Default
                                  </Badge>
                                )}
                                <Badge variant={provider.is_active ? 'default' : 'secondary'}>
                                  {provider.is_active ? 'Aktif' : 'Pasif'}
                                </Badge>
                                {provider.test_status === 'success' && (
                                  <Badge variant="outline" className="text-green-600 border-green-600">
                                    <CheckCircle2 className="w-3 h-3 mr-1" />
                                    Test OK
                                  </Badge>
                                )}
                                {provider.test_status === 'failed' && (
                                  <Badge variant="outline" className="text-red-600 border-red-600">
                                    <AlertCircle className="w-3 h-3 mr-1" />
                                    Test Fail
                                  </Badge>
                                )}
                              </div>
                              
                              <div className="text-sm text-muted-foreground space-y-1">
                                <p>
                                  <span className="font-medium">Model:</span> {provider.model_name}
                                  {provider.discovered_models && provider.discovered_models.length > 0 && (
                                    <Badge variant="secondary" className="ml-2 text-xs">
                                      📡 Live: {provider.discovered_models.length} model
                                    </Badge>
                                  )}
                                </p>
                                <p>
                                  <span className="font-medium">Provider:</span>{' '}
                                  {providerCatalog[provider.provider_family]?.display_name || provider.provider_family}
                                  {providerCatalog[provider.provider_family]?.is_self_hosted && (
                                    <Badge variant="outline" className="ml-2 text-xs">
                                      <Server className="w-3 h-3 mr-1" />
                                      Self-Hosted
                                    </Badge>
                                  )}
                                </p>
                                {provider.api_base_url && (
                                  <p><span className="font-medium">Endpoint:</span> {provider.api_base_url}</p>
                                )}
                                <p>
                                  <span className="font-medium">API Key:</span>{' '}
                                  {provider.has_api_key ? '✅ Yapılandırılmış' : '❌ Eksik'}
                                </p>
                                {provider.discovered_models && provider.discovered_models.length > 0 && (
                                  <p>
                                    <span className="font-medium">Keşfedilen Modeller:</span>{' '}
                                    {provider.discovered_models.length} model
                                    {provider.models_fetched_at && (
                                      <span className="text-xs ml-1">
                                        ({new Date(provider.models_fetched_at).toLocaleDateString('tr-TR')})
                                      </span>
                                    )}
                                  </p>
                                )}
                                {provider.last_tested_at && (
                                  <p className="text-xs">
                                    <span className="font-medium">Son Test:</span>{' '}
                                    {new Date(provider.last_tested_at).toLocaleString('tr-TR')}
                                  </p>
                                )}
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
                                title="Bağlantıyı test et"
                              >
                                {testingId === provider.id ? (
                                  <Loader2 className="w-4 h-4 animate-spin" />
                                ) : (
                                  <TestTube className="w-4 h-4" />
                                )}
                              </Button>
                              
                              {providerCatalog[provider.provider_family]?.supports_model_fetch && (
                                <Button
                                  size="sm"
                                  variant="outline"
                                  onClick={() => handleRefreshModels(provider.id)}
                                  disabled={testingId === provider.id}
                                  title="Modelleri yeniden yükle"
                                >
                                  <RefreshCw className={`w-4 h-4 ${testingId === provider.id ? 'animate-spin' : ''}`} />
                                </Button>
                              )}
                              
                              {!provider.is_default && provider.is_active && (
                                <Button
                                  size="sm"
                                  variant="outline"
                                  onClick={() => handleSetDefault(provider.id)}
                                  title="Default yap"
                                >
                                  <Star className="w-4 h-4" />
                                </Button>
                              )}
                              
                              <Switch
                                checked={provider.is_active}
                                onCheckedChange={() => handleToggle(provider.id)}
                              />

                              <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => handleDelete(provider.id)}
                              >
                                <X className="w-4 h-4 text-red-500" />
                              </Button>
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

      {/* Add/Edit Provider Dialog - WIZARD FLOW */}
      <Dialog open={isDialogOpen} onOpenChange={(open) => {
        setIsDialogOpen(open);
        if (!open) resetWizard();
      }}>
        <DialogContent className="max-w-3xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Yeni AI Provider Ekle</DialogTitle>
            <DialogDescription>
              {wizardStep === 1 && 'Provider türünü seçin'}
              {wizardStep === 2 && 'Credentials ve endpoint bilgilerini girin'}
              {wizardStep === 3 && 'Bağlantıyı test edin'}
              {wizardStep === 4 && 'Model seçin'}
              {wizardStep === 5 && 'Son ayarlar ve kaydet'}
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-6 py-4">
            {/* Progress Indicator */}
            <div className="flex items-center justify-between mb-6">
              {[1, 2, 3, 4, 5].map((step) => (
                <div key={step} className="flex items-center">
                  <div className={`
                    w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                    ${wizardStep >= step ? 'bg-primary text-white' : 'bg-gray-200 text-gray-500'}
                  `}>
                    {step}
                  </div>
                  {step < 5 && (
                    <div className={`w-12 h-0.5 ${wizardStep > step ? 'bg-primary' : 'bg-gray-200'}`} />
                  )}
                </div>
              ))}
            </div>

            {/* Step 1: Deployment Type & Provider Selection */}
            {wizardStep === 1 && (
              <div className="space-y-6">
                <div>
                  <Label className="text-base font-semibold mb-3 block">Deployment Türü Seçin</Label>
                  <div className="grid grid-cols-2 gap-4">
                    <Card 
                      className={`cursor-pointer transition-all ${deploymentType === 'hosted' ? 'ring-2 ring-primary' : 'hover:bg-accent'}`}
                      onClick={() => {
                        setDeploymentType('hosted');
                        setFormData({...formData, provider_family: 'openai', api_base_url: ''});
                      }}
                    >
                      <CardContent className="p-6 text-center">
                        <Cloud className="w-12 h-12 mx-auto mb-3 text-primary" />
                        <h3 className="font-semibold mb-2">Hosted API</h3>
                        <p className="text-xs text-muted-foreground">
                          OpenAI, Gemini, Claude gibi bulut servisleri
                        </p>
                      </CardContent>
                    </Card>

                    <Card 
                      className={`cursor-pointer transition-all ${deploymentType === 'selfhosted' ? 'ring-2 ring-primary' : 'hover:bg-accent'}`}
                      onClick={() => {
                        setDeploymentType('selfhosted');
                        setFormData({...formData, provider_family: 'ollama', api_base_url: 'http://localhost:11434'});
                      }}
                    >
                      <CardContent className="p-6 text-center">
                        <Server className="w-12 h-12 mx-auto mb-3 text-primary" />
                        <h3 className="font-semibold mb-2">Self-Hosted</h3>
                        <p className="text-xs text-muted-foreground">
                          Ollama, vLLM, ComfyUI gibi yerel modeller
                        </p>
                      </CardContent>
                    </Card>
                  </div>
                </div>

                <Separator />

                <div className="space-y-3">
                  <Label className="text-base font-semibold">Provider Seçin</Label>
                  <Select
                    value={formData.provider_family}
                    onValueChange={handleProviderFamilyChange}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {(deploymentType === 'hosted' ? getHostedProviders() : getSelfHostedProviders()).map(p => (
                        <SelectItem key={p.value} value={p.value}>{p.label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>

                  {/* Provider Info Card */}
                  {getCurrentProviderInfo().display_name && (
                    <Card className="bg-accent">
                      <CardContent className="p-4">
                        <div className="flex items-start gap-3">
                          <div className="text-3xl">{getCurrentProviderInfo().logo}</div>
                          <div className="flex-1">
                            <h4 className="font-semibold mb-1">{getCurrentProviderInfo().display_name}</h4>
                            <div className="flex flex-wrap gap-1 mb-2">
                              {getCurrentProviderInfo().capabilities?.map(cap => renderCapabilityBadge(cap))}
                            </div>
                            <div className="text-xs text-muted-foreground space-y-1">
                              <p>
                                🔑 API Key: {getCurrentProviderInfo().requires_api_key ? 'Gerekli' : 'Opsiyonel'}
                              </p>
                              <p>
                                🔄 Live Model Fetch: {getCurrentProviderInfo().supports_model_fetch ? 'Destekleniyor' : 'Catalog kullanılır'}
                              </p>
                            </div>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  )}
                </div>

                <div className="flex justify-end">
                  <Button onClick={() => setWizardStep(2)}>
                    Devam Et
                  </Button>
                </div>
              </div>
            )}

            {/* Step 2: Credentials & Endpoint */}
            {wizardStep === 2 && (
              <div className="space-y-4">
                {/* Self-Hosted: Base URL */}
                {getCurrentProviderInfo().is_self_hosted && (
                  <div className="space-y-2">
                    <Label>API Base URL *</Label>
                    <Input
                      value={formData.api_base_url}
                      onChange={(e) => setFormData({...formData, api_base_url: e.target.value})}
                      placeholder={getCurrentProviderInfo().default_base_url || "http://localhost:11434"}
                    />
                    <p className="text-xs text-muted-foreground">
                      OpenAI-compatible endpoint URL'i
                    </p>
                  </div>
                )}

                {/* API Key */}
                {getCurrentProviderInfo().requires_api_key && (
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
                        className="absolute right-1 top-1 h-8"
                        onClick={() => setShowSecrets({...showSecrets, api_key: !showSecrets.api_key})}
                      >
                        {showSecrets.api_key ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                    </div>
                  </div>
                )}

                {/* API Secret (for some providers) */}
                {formData.provider_family === 'elevenlabs' && (
                  <div className="space-y-2">
                    <Label>API Secret (opsiyonel)</Label>
                    <Input
                      type="password"
                      value={formData.api_secret}
                      onChange={(e) => setFormData({...formData, api_secret: e.target.value})}
                      placeholder="API Secret"
                    />
                  </div>
                )}

                {/* Advanced Settings Toggle */}
                <details className="border rounded-lg p-4">
                  <summary className="cursor-pointer font-medium text-sm">
                    Gelişmiş Ayarlar (opsiyonel)
                  </summary>
                  <div className="grid grid-cols-2 gap-4 mt-4">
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
                </details>

                <div className="flex gap-3 pt-4">
                  <Button variant="outline" onClick={() => setWizardStep(1)}>
                    Geri
                  </Button>
                  <Button onClick={() => setWizardStep(3)} className="flex-1">
                    Devam Et: Test Connection
                  </Button>
                </div>
              </div>
            )}

            {/* Step 3: Test Connection & Fetch Models */}
            {wizardStep === 3 && (
              <div className="space-y-4">
                <Card className="bg-accent">
                  <CardContent className="p-6 text-center">
                    {!connectionTested ? (
                      <>
                        <Zap className="w-16 h-16 mx-auto mb-4 text-primary" />
                        <h3 className="font-semibold text-lg mb-2">Bağlantıyı Test Et</h3>
                        <p className="text-sm text-muted-foreground mb-6">
                          Provider bağlantınızı doğrulayıp kullanılabilir modelleri keşfedin
                        </p>
                        <Button 
                          onClick={handleTestConnection}
                          disabled={testingId === 'connection'}
                          size="lg"
                        >
                          {testingId === 'connection' ? (
                            <>
                              <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                              Test Ediliyor...
                            </>
                          ) : (
                            <>
                              <TestTube className="w-5 h-5 mr-2" />
                              Test Connection
                            </>
                          )}
                        </Button>
                      </>
                    ) : (
                      <>
                        {testResult?.success ? (
                          <>
                            <CheckCircle2 className="w-16 h-16 mx-auto mb-4 text-green-600" />
                            <h3 className="font-semibold text-lg mb-2 text-green-700">Bağlantı Başarılı!</h3>
                            <p className="text-sm text-muted-foreground mb-4">{testResult.message}</p>
                            
                            {fetchingModels ? (
                              <div className="flex items-center justify-center gap-2">
                                <Loader2 className="w-5 h-5 animate-spin" />
                                <span>Modeller yükleniyor...</span>
                              </div>
                            ) : (
                              <div className="space-y-2">
                                <Badge variant="default" className="text-sm px-4 py-2">
                                  {availableModels.length} Model Bulundu
                                  {modelSource === 'live' && ' (Live API)'}
                                  {modelSource === 'catalog' && ' (Catalog)'}
                                </Badge>
                              </div>
                            )}
                          </>
                        ) : (
                          <>
                            <AlertCircle className="w-16 h-16 mx-auto mb-4 text-red-600" />
                            <h3 className="font-semibold text-lg mb-2 text-red-700">Bağlantı Başarısız</h3>
                            <p className="text-sm text-muted-foreground mb-4">{testResult?.message}</p>
                            <div className="flex gap-3 justify-center">
                              <Button 
                                variant="outline"
                                onClick={handleTestConnection}
                              >
                                <RefreshCw className="w-4 h-4 mr-2" />
                                Tekrar Dene
                              </Button>
                              <Button
                                variant="secondary"
                                onClick={loadCatalogModels}
                                disabled={fetchingModels}
                              >
                                {fetchingModels ? (
                                  <>
                                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                    Yükleniyor...
                                  </>
                                ) : (
                                  <>
                                    📚 Catalog'dan Devam Et
                                  </>
                                )}
                              </Button>
                            </div>
                          </>
                        )}
                      </>
                    )}
                  </CardContent>
                </Card>

                <div className="flex gap-3">
                  <Button variant="outline" onClick={() => setWizardStep(2)}>
                    Geri
                  </Button>
                  {availableModels.length > 0 && (
                    <Button onClick={() => setWizardStep(4)} className="flex-1">
                      Model Seç ({availableModels.length} model mevcut)
                    </Button>
                  )}
                </div>
              </div>
            )}

            {/* Step 4: Model Selection */}
            {wizardStep === 4 && (
              <div className="space-y-4">
                {/* Search Bar */}
                <div className="relative">
                  <Search className="absolute left-3 top-3 w-4 h-4 text-muted-foreground" />
                  <Input
                    placeholder="Model ara... (örn: gpt-4, gemini, llama)"
                    value={modelSearchTerm}
                    onChange={(e) => setModelSearchTerm(e.target.value)}
                    className="pl-10"
                  />
                </div>

                {/* Model Grid */}
                <div className="grid grid-cols-1 gap-3 max-h-96 overflow-y-auto">
                  {getFilteredModels().length === 0 && modelSearchTerm ? (
                    <div className="text-center py-8 text-muted-foreground">
                      <Search className="w-8 h-8 mx-auto mb-2 opacity-50" />
                      <p>Eşleşen model bulunamadı</p>
                    </div>
                  ) : getFilteredModels().length === 0 && !modelSearchTerm ? (
                    <Card className="bg-accent">
                      <CardContent className="p-8 text-center">
                        <Server className="w-12 h-12 mx-auto mb-3 text-muted-foreground opacity-50" />
                        <h4 className="font-semibold mb-2">Catalog'da Model Bulunamadı</h4>
                        <p className="text-sm text-muted-foreground mb-4">
                          {getCurrentProviderInfo().is_self_hosted 
                            ? 'Self-hosted provider için model ID\'yi manuel girmeniz gerekiyor. Instance\'ınızda mevcut model adını aşağıya girin.'
                            : 'Bu provider için curated model listesi henüz eklenmemiş. Manuel olarak model ID girebilirsiniz.'}
                        </p>
                        <Badge variant="outline" className="text-xs">
                          ⬇️ "Manuel Model ID Gir" bölümünü kullanın
                        </Badge>
                      </CardContent>
                    </Card>
                  ) : (
                    getFilteredModels().map((model) => (
                      <Card
                        key={model.model_id}
                        className={`cursor-pointer transition-all hover:shadow-md ${
                          formData.model_name === model.model_id ? 'ring-2 ring-primary bg-accent' : ''
                        }`}
                        onClick={() => handleModelSelect(model.model_id)}
                      >
                        <CardContent className="p-4">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-2 mb-2">
                                <h4 className="font-semibold">{model.display_name || model.model_id}</h4>
                                {model.deprecated && (
                                  <Badge variant="outline" className="text-xs text-orange-600">
                                    Deprecated
                                  </Badge>
                                )}
                                {model.cost_tier && renderCostTierBadge(model.cost_tier)}
                              </div>
                              
                              <div className="flex flex-wrap gap-1 mb-2">
                                {model.capabilities?.map((cap) => (
                                  <span key={cap}>{renderCapabilityBadge(cap)}</span>
                                ))}
                              </div>

                              <div className="text-xs text-muted-foreground space-y-1">
                                <p><span className="font-medium">Model ID:</span> {model.model_id}</p>
                                {model.context_limit && (
                                  <p><span className="font-medium">Context:</span> {model.context_limit.toLocaleString()} tokens</p>
                                )}
                                {model.supports_streaming && (
                                  <p>⚡ Streaming destekli</p>
                                )}
                                {model.release_date && (
                                  <p><span className="font-medium">Release:</span> {model.release_date}</p>
                                )}
                              </div>
                            </div>

                            {formData.model_name === model.model_id && (
                              <CheckCircle2 className="w-6 h-6 text-primary flex-shrink-0" />
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    ))
                  )}
                </div>

                {/* Manual Input Fallback */}
                <details 
                  className="border rounded-lg p-4" 
                  open={availableModels.length === 0}
                >
                  <summary className="cursor-pointer font-medium text-sm text-muted-foreground">
                    ⚙️ Manuel Model ID Gir {availableModels.length === 0 ? '(Gerekli)' : '(Advanced)'}
                  </summary>
                  <div className="mt-3 space-y-2">
                    <Label>Custom Model ID</Label>
                    <Input
                      value={formData.model_name}
                      onChange={(e) => setFormData({...formData, model_name: e.target.value})}
                      placeholder="Örn: custom-model-v1, my-fine-tune"
                    />
                    <p className="text-xs text-muted-foreground">
                      Listede olmayan veya custom fine-tuned model kullanmak için
                    </p>
                  </div>
                </details>

                <div className="flex gap-3">
                  <Button variant="outline" onClick={() => setWizardStep(3)}>
                    Geri
                  </Button>
                  <Button 
                    onClick={() => setWizardStep(5)} 
                    className="flex-1"
                    disabled={!formData.model_name}
                  >
                    Devam Et: Kaydet
                  </Button>
                </div>
              </div>
            )}

            {/* Step 5: Finalize & Save */}
            {wizardStep === 5 && (
              <div className="space-y-4">
                {/* Summary Card */}
                <Card className="bg-accent">
                  <CardContent className="p-4">
                    <h4 className="font-semibold mb-3">Seçilen Konfigürasyon</h4>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Provider:</span>
                        <span className="font-medium">{getCurrentProviderInfo().display_name}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Model:</span>
                        <span className="font-medium">{formData.model_name}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Tip:</span>
                        <span className="font-medium">
                          {PROVIDER_TYPES.find(t => t.value === formData.provider_type)?.label}
                        </span>
                      </div>
                      {formData.api_base_url && (
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Endpoint:</span>
                          <span className="font-medium text-xs">{formData.api_base_url}</span>
                        </div>
                      )}
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">API Key:</span>
                        <span className="font-medium">{formData.api_key ? '✅ Yapılandırıldı' : '❌ Eksik'}</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Provider Name */}
                <div className="space-y-2">
                  <Label>Provider Adı *</Label>
                  <Input
                    value={formData.provider_name}
                    onChange={(e) => setFormData({...formData, provider_name: e.target.value})}
                    placeholder={`Örn: Üretim ${getCurrentProviderInfo().display_name}, ${formData.model_name}`}
                  />
                  <p className="text-xs text-muted-foreground">
                    Bu provider'ı tanımlamak için açıklayıcı bir isim
                  </p>
                </div>

                {/* Status Toggles */}
                <div className="space-y-3 border rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <Label>Aktif</Label>
                      <p className="text-xs text-muted-foreground">Provider hemen kullanıma hazır mı?</p>
                    </div>
                    <Switch
                      checked={formData.is_active}
                      onCheckedChange={(checked) => setFormData({...formData, is_active: checked})}
                    />
                  </div>

                  <Separator />

                  <div className="flex items-center justify-between">
                    <div>
                      <Label>Default Provider</Label>
                      <p className="text-xs text-muted-foreground">Bu tip için varsayılan olarak kullan</p>
                    </div>
                    <Switch
                      checked={formData.is_default}
                      onCheckedChange={(checked) => setFormData({...formData, is_default: checked})}
                    />
                  </div>
                </div>

                <div className="flex gap-3">
                  <Button variant="outline" onClick={() => setWizardStep(4)}>
                    Geri
                  </Button>
                  <Button onClick={handleSave} className="flex-1" disabled={loading}>
                    {loading ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Kaydediliyor...
                      </>
                    ) : (
                      <>
                        <Save className="w-4 h-4 mr-2" />
                        Kaydet ve Tamamla
                      </>
                    )}
                  </Button>
                </div>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
