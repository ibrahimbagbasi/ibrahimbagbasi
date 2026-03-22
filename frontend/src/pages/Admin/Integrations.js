import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Settings, Check, X, Eye, EyeOff, TestTube, Loader2, Save, Plus, Edit } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Switch } from '../../components/ui/switch';
import { Badge } from '../../components/ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '../../components/ui/dialog';
import { useToast } from '../../components/ui/use-toast';
import api from '../../services/api';

const PLATFORMS = [
  { id: 'x', name: 'X (Twitter)', icon: '𝕏', color: 'bg-black' },
  { id: 'instagram', name: 'Instagram', icon: '📷', color: 'bg-gradient-to-br from-purple-500 to-pink-500' },
  { id: 'tiktok', name: 'TikTok', icon: '🎵', color: 'bg-black' },
  { id: 'facebook', name: 'Facebook', icon: '👍', color: 'bg-blue-600' }
];

const OAUTH_VERSIONS = [
  { value: '1.0a', label: 'OAuth 1.0a' },
  { value: '2.0', label: 'OAuth 2.0' }
];

const SCOPES = {
  x: ['tweet.read', 'tweet.write', 'users.read', 'offline.access'],
  instagram: ['instagram_basic', 'instagram_content_publish', 'pages_read_engagement'],
  tiktok: ['user.info.basic', 'video.upload', 'video.publish'],
  facebook: ['pages_manage_posts', 'pages_read_engagement', 'pages_show_list']
};

export default function Integrations() {
  const { t } = useTranslation();
  const { toast } = useToast();
  const [integrations, setIntegrations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedPlatform, setSelectedPlatform] = useState(null);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [showSecrets, setShowSecrets] = useState({});
  const [testingId, setTestingId] = useState(null);

  const [formData, setFormData] = useState({
    platform_type: 'x',
    display_name: '',
    oauth_version: '2.0',
    scope: 'system',
    api_key: '',
    api_secret: '',
    client_id: '',
    client_secret: '',
    access_token: '',
    access_token_secret: '',
    bearer_token: '',
    redirect_uri: '',
    callback_url: '',
    scopes: [],
    is_active: true,
    custom_settings: {}
  });

  useEffect(() => {
    fetchIntegrations();
  }, []);

  const fetchIntegrations = async () => {
    try {
      const response = await api.get('/api/admin/integrations');
      setIntegrations(response.data);
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: 'Entegrasyonlar yüklenemedi'
      });
    } finally {
      setLoading(false);
    }
  };

  const openPlatformDialog = (platform) => {
    const existing = integrations.find(i => i.platform_type === platform.id && i.scope === 'system');
    
    if (existing) {
      // Edit mode
      setFormData({
        ...formData,
        id: existing.id,
        platform_type: existing.platform_type,
        display_name: existing.display_name,
        oauth_version: existing.oauth_version,
        redirect_uri: existing.redirect_uri || `${window.location.origin}/oauth/${platform.id}/callback`,
        callback_url: existing.callback_url || '',
        scopes: existing.scopes || SCOPES[platform.id] || [],
        is_active: existing.is_active,
        // Keep credentials empty for security (user must re-enter to update)
        api_key: '',
        api_secret: '',
        client_id: '',
        client_secret: '',
        access_token: '',
        bearer_token: ''
      });
    } else {
      // New mode
      setFormData({
        platform_type: platform.id,
        display_name: platform.name,
        oauth_version: '2.0',
        scope: 'system',
        api_key: '',
        api_secret: '',
        client_id: '',
        client_secret: '',
        access_token: '',
        access_token_secret: '',
        bearer_token: '',
        redirect_uri: `${window.location.origin}/oauth/${platform.id}/callback`,
        callback_url: `${window.location.origin}/oauth/${platform.id}/callback`,
        scopes: SCOPES[platform.id] || [],
        is_active: true,
        custom_settings: {}
      });
    }
    
    setSelectedPlatform(platform);
    setIsDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      setLoading(true);
      await api.post('/api/admin/integrations', formData);
      
      toast({
        title: '✅ Başarılı',
        description: 'Entegrasyon kaydedildi'
      });
      
      setIsDialogOpen(false);
      fetchIntegrations();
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

  const handleTest = async (integrationId) => {
    setTestingId(integrationId);
    try {
      const response = await api.post(`/api/admin/integrations/${integrationId}/test`);
      
      toast({
        title: response.data.success ? '✅ Başarılı' : '❌ Başarısız',
        description: response.data.message
      });
      
      fetchIntegrations();
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Test Hatası',
        description: error.response?.data?.detail || 'Bağlantı testi başarısız'
      });
    } finally {
      setTestingId(null);
    }
  };

  const handleToggle = async (integrationId, currentStatus) => {
    try {
      await api.patch(`/api/admin/integrations/${integrationId}/toggle`);
      
      toast({
        title: '✅ Güncellendi',
        description: currentStatus ? 'Entegrasyon pasif edildi' : 'Entegrasyon aktif edildi'
      });
      
      fetchIntegrations();
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: 'Durum değiştirilemedi'
      });
    }
  };

  const getPlatformIntegration = (platformId) => {
    return integrations.find(i => i.platform_type === platformId && i.scope === 'system');
  };

  if (loading && integrations.length === 0) {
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
          <h1 className="text-3xl font-bold">Platform Entegrasyonları</h1>
          <p className="text-muted-foreground mt-1">
            Sosyal medya platformlarınızı bağlayın ve yönetin
          </p>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        {PLATFORMS.map(platform => {
          const integration = getPlatformIntegration(platform.id);
          const isConfigured = integration?.is_configured;
          const isActive = integration?.is_active;
          const testStatus = integration?.test_status;

          return (
            <Card key={platform.id} className="relative overflow-hidden">
              <div className={`absolute top-0 left-0 right-0 h-1 ${platform.color}`} />
              
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className={`w-12 h-12 ${platform.color} rounded-lg flex items-center justify-center text-2xl text-white`}>
                      {platform.icon}
                    </div>
                    <div>
                      <CardTitle className="text-lg">{platform.name}</CardTitle>
                      <div className="flex gap-2 mt-1">
                        {isConfigured ? (
                          <Badge variant={isActive ? 'default' : 'secondary'} className="text-xs">
                            {isActive ? 'Aktif' : 'Pasif'}
                          </Badge>
                        ) : (
                          <Badge variant="outline" className="text-xs">Yapılandırılmamış</Badge>
                        )}
                        
                        {testStatus === 'success' && (
                          <Badge variant="outline" className="text-xs text-green-600">
                            <Check className="w-3 h-3 mr-1" />
                            Test OK
                          </Badge>
                        )}
                        
                        {testStatus === 'failed' && (
                          <Badge variant="outline" className="text-xs text-red-600">
                            <X className="w-3 h-3 mr-1" />
                            Test Başarısız
                          </Badge>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </CardHeader>

              <CardContent className="space-y-3">
                {isConfigured && (
                  <div className="space-y-2 text-sm text-muted-foreground">
                    <div className="flex items-center justify-between">
                      <span>OAuth:</span>
                      <span className="font-medium">{integration.oauth_version}</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Client ID:</span>
                      <span className="font-mono text-xs">
                        {integration.has_client_id ? '••••••••' : '-'}
                      </span>
                    </div>
                  </div>
                )}

                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant={isConfigured ? 'outline' : 'default'}
                    className="flex-1"
                    onClick={() => openPlatformDialog(platform)}
                  >
                    {isConfigured ? <Edit className="w-4 h-4 mr-1" /> : <Plus className="w-4 h-4 mr-1" />}
                    {isConfigured ? 'Düzenle' : 'Yapılandır'}
                  </Button>
                  
                  {isConfigured && (
                    <>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => handleTest(integration.id)}
                        disabled={testingId === integration.id}
                      >
                        {testingId === integration.id ? (
                          <Loader2 className="w-4 h-4 animate-spin" />
                        ) : (
                          <TestTube className="w-4 h-4" />
                        )}
                      </Button>
                      
                      <Switch
                        checked={isActive}
                        onCheckedChange={() => handleToggle(integration.id, isActive)}
                      />
                    </>
                  )}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Configuration Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              {selectedPlatform?.icon} {selectedPlatform?.name} Entegrasyonu
            </DialogTitle>
            <DialogDescription>
              API credentials ve OAuth ayarlarını girin
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-6 py-4">
            {/* Display Name */}
            <div className="space-y-2">
              <Label>Görünen Ad</Label>
              <Input
                value={formData.display_name}
                onChange={(e) => setFormData({...formData, display_name: e.target.value})}
                placeholder="Örn: SignalForge X Hesabı"
              />
            </div>

            {/* OAuth Version */}
            <div className="space-y-2">
              <Label>OAuth Versiyonu</Label>
              <Select
                value={formData.oauth_version}
                onValueChange={(value) => setFormData({...formData, oauth_version: value})}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {OAUTH_VERSIONS.map(v => (
                    <SelectItem key={v.value} value={v.value}>{v.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Credentials based on OAuth version */}
            <div className="space-y-4">
              <Label className="text-base font-semibold">API Credentials</Label>
              
              {/* Client ID & Secret (OAuth 2.0) */}
              {formData.oauth_version === '2.0' && (
                <>
                  <div className="space-y-2">
                    <Label>Client ID *</Label>
                    <div className="relative">
                      <Input
                        type={showSecrets.client_id ? 'text' : 'password'}
                        value={formData.client_id}
                        onChange={(e) => setFormData({...formData, client_id: e.target.value})}
                        placeholder="OAuth 2.0 Client ID"
                      />
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        className="absolute right-1 top-1"
                        onClick={() => setShowSecrets({...showSecrets, client_id: !showSecrets.client_id})}
                      >
                        {showSecrets.client_id ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label>Client Secret *</Label>
                    <div className="relative">
                      <Input
                        type={showSecrets.client_secret ? 'text' : 'password'}
                        value={formData.client_secret}
                        onChange={(e) => setFormData({...formData, client_secret: e.target.value})}
                        placeholder="OAuth 2.0 Client Secret"
                      />
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        className="absolute right-1 top-1"
                        onClick={() => setShowSecrets({...showSecrets, client_secret: !showSecrets.client_secret})}
                      >
                        {showSecrets.client_secret ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label>Bearer Token (opsiyonel)</Label>
                    <div className="relative">
                      <Input
                        type={showSecrets.bearer_token ? 'text' : 'password'}
                        value={formData.bearer_token}
                        onChange={(e) => setFormData({...formData, bearer_token: e.target.value})}
                        placeholder="Bearer token (OAuth flow sonrası otomatik alınır)"
                      />
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        className="absolute right-1 top-1"
                        onClick={() => setShowSecrets({...showSecrets, bearer_token: !showSecrets.bearer_token})}
                      >
                        {showSecrets.bearer_token ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                    </div>
                  </div>
                </>
              )}

              {/* API Key & Secret (OAuth 1.0a or general) */}
              {formData.oauth_version === '1.0a' && (
                <>
                  <div className="space-y-2">
                    <Label>API Key / Consumer Key *</Label>
                    <div className="relative">
                      <Input
                        type={showSecrets.api_key ? 'text' : 'password'}
                        value={formData.api_key}
                        onChange={(e) => setFormData({...formData, api_key: e.target.value})}
                        placeholder="API Key"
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

                  <div className="space-y-2">
                    <Label>API Secret / Consumer Secret *</Label>
                    <div className="relative">
                      <Input
                        type={showSecrets.api_secret ? 'text' : 'password'}
                        value={formData.api_secret}
                        onChange={(e) => setFormData({...formData, api_secret: e.target.value})}
                        placeholder="API Secret"
                      />
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        className="absolute right-1 top-1"
                        onClick={() => setShowSecrets({...showSecrets, api_secret: !showSecrets.api_secret})}
                      >
                        {showSecrets.api_secret ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label>Access Token (opsiyonel)</Label>
                    <Input
                      type={showSecrets.access_token ? 'text' : 'password'}
                      value={formData.access_token}
                      onChange={(e) => setFormData({...formData, access_token: e.target.value})}
                      placeholder="Access Token"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label>Access Token Secret (opsiyonel)</Label>
                    <Input
                      type={showSecrets.access_token_secret ? 'text' : 'password'}
                      value={formData.access_token_secret}
                      onChange={(e) => setFormData({...formData, access_token_secret: e.target.value})}
                      placeholder="Access Token Secret"
                    />
                  </div>
                </>
              )}
            </div>

            {/* Redirect URI */}
            <div className="space-y-2">
              <Label>Redirect URI / Callback URL</Label>
              <Input
                value={formData.redirect_uri}
                onChange={(e) => setFormData({...formData, redirect_uri: e.target.value})}
                placeholder="https://yourdomain.com/oauth/x/callback"
              />
              <p className="text-xs text-muted-foreground">
                Bu URL'yi platform developer konsolunda Callback URL olarak ekleyin
              </p>
            </div>

            {/* Scopes */}
            <div className="space-y-2">
              <Label>OAuth Scopes</Label>
              <div className="flex flex-wrap gap-2">
                {(SCOPES[selectedPlatform?.id] || []).map(scope => (
                  <Badge
                    key={scope}
                    variant={formData.scopes.includes(scope) ? 'default' : 'outline'}
                    className="cursor-pointer"
                    onClick={() => {
                      const newScopes = formData.scopes.includes(scope)
                        ? formData.scopes.filter(s => s !== scope)
                        : [...formData.scopes, scope];
                      setFormData({...formData, scopes: newScopes});
                    }}
                  >
                    {scope}
                  </Badge>
                ))}
              </div>
            </div>

            {/* Active Toggle */}
            <div className="flex items-center justify-between">
              <Label>Entegrasyonu Aktif Et</Label>
              <Switch
                checked={formData.is_active}
                onCheckedChange={(checked) => setFormData({...formData, is_active: checked})}
              />
            </div>

            {/* Save Button */}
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
