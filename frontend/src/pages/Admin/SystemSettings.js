import React, { useState, useEffect } from 'react';
import { Settings, Save, Loader2, Server, Globe, Shield } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Switch } from '../../components/ui/switch';
import { useToast } from '../../components/ui/use-toast';
import api from '../../services/api';

const TIMEZONES = [
  'Europe/Istanbul',
  'America/New_York',
  'America/Los_Angeles',
  'Europe/London',
  'Asia/Tokyo',
  'Asia/Dubai'
];

const LANGUAGES = [
  { code: 'tr', label: 'Türkçe' },
  { code: 'en', label: 'English' },
  { code: 'ar', label: 'العربية' },
  { code: 'es', label: 'Español' }
];

export default function SystemSettings() {
  const { toast } = useToast();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [settings, setSettings] = useState({
    app_name: 'SignalForge AI News Engine',
    app_domain: 'http://localhost:3000',
    admin_email: '',
    default_timezone: 'Europe/Istanbul',
    default_language: 'tr',
    mock_mode_default: false,
    deployment_type: 'self_hosted'
  });

  useEffect(() => {
    fetchSettings();
  }, []);

  const fetchSettings = async () => {
    try {
      const response = await api.get('/api/admin/system/settings');
      setSettings(response.data);
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: 'Sistem ayarları yüklenemedi'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await api.put('/api/admin/system/settings', settings);
      
      toast({
        title: '✅ Başarılı',
        description: 'Sistem ayarları güncellendi'
      });
    } catch (error) {
      toast({
        variant: 'destructive',
        title: 'Hata',
        description: error.response?.data?.detail || 'Kaydetme başarısız'
      });
    } finally {
      setSaving(false);
    }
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
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Sistem Ayarları</h1>
          <p className="text-muted-foreground mt-1">
            Self-hosted kurulum yapılandırması
          </p>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-1 lg:grid-cols-2">
        {/* General Settings */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Settings className="w-5 h-5" />
              Genel Ayarlar
            </CardTitle>
            <CardDescription>Temel uygulama yapılandırması</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label>Uygulama Adı</Label>
              <Input
                value={settings.app_name}
                onChange={(e) => setSettings({...settings, app_name: e.target.value})}
                placeholder="SignalForge AI News Engine"
              />
            </div>

            <div className="space-y-2">
              <Label>Admin E-posta</Label>
              <Input
                type="email"
                value={settings.admin_email || ''}
                onChange={(e) => setSettings({...settings, admin_email: e.target.value})}
                placeholder="admin@example.com"
              />
            </div>

            <div className="space-y-2">
              <Label>Varsayılan Dil</Label>
              <Select
                value={settings.default_language}
                onValueChange={(value) => setSettings({...settings, default_language: value})}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {LANGUAGES.map(lang => (
                    <SelectItem key={lang.code} value={lang.code}>{lang.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Varsayılan Zaman Dilimi</Label>
              <Select
                value={settings.default_timezone}
                onValueChange={(value) => setSettings({...settings, default_timezone: value})}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {TIMEZONES.map(tz => (
                    <SelectItem key={tz} value={tz}>{tz}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>

        {/* Deployment Settings */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Server className="w-5 h-5" />
              Deployment Ayarları
            </CardTitle>
            <CardDescription>Kurulum ve domain yapılandırması</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label>Uygulama Domain</Label>
              <Input
                value={settings.app_domain}
                onChange={(e) => setSettings({...settings, app_domain: e.target.value})}
                placeholder="https://yourdomain.com"
              />
              <p className="text-xs text-muted-foreground">
                OAuth callback URL'leri için kullanılır
              </p>
            </div>

            <div className="space-y-2">
              <Label>Deployment Tipi</Label>
              <Input
                value={settings.deployment_type}
                disabled
                className="bg-muted"
              />
              <p className="text-xs text-muted-foreground">
                Self-hosted deployment
              </p>
            </div>

            <div className="flex items-center justify-between">
              <div>
                <Label>Mock Mode (Varsayılan)</Label>
                <p className="text-xs text-muted-foreground">
                  Credentials olmadan test modu
                </p>
              </div>
              <Switch
                checked={settings.mock_mode_default}
                onCheckedChange={(checked) => setSettings({...settings, mock_mode_default: checked})}
              />
            </div>
          </CardContent>
        </Card>

        {/* Installation Info */}
        <Card className="md:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Globe className="w-5 h-5" />
              Kurulum Bilgileri
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-3 gap-4 text-sm">
              <div>
                <p className="text-muted-foreground mb-1">Kurulum ID</p>
                <p className="font-mono text-xs">{settings.installation_id || 'Yükleniyor...'}</p>
              </div>
              <div>
                <p className="text-muted-foreground mb-1">Oluşturma Tarihi</p>
                <p className="font-medium">{settings.created_at ? new Date(settings.created_at).toLocaleDateString('tr-TR') : '-'}</p>
              </div>
              <div>
                <p className="text-muted-foreground mb-1">Son Güncelleme</p>
                <p className="font-medium">{settings.updated_at ? new Date(settings.updated_at).toLocaleDateString('tr-TR') : '-'}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Save Button */}
      <div className="flex justify-end">
        <Button onClick={handleSave} disabled={saving} size="lg">
          {saving ? (
            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
          ) : (
            <Save className="w-4 h-4 mr-2" />
          )}
          Değişiklikleri Kaydet
        </Button>
      </div>
    </div>
  );
}
