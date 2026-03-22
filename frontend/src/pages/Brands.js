import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { brandAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Badge } from '../components/ui/badge';
import { toast } from '../hooks/use-toast';
import {
  Building2, Plus, Twitter, Instagram, Video, Link, LinkOff,
  Loader2, Trash2, Settings
} from 'lucide-react';

const Brands = () => {
  const { t } = useTranslation();
  const { currentWorkspace } = useAuth();
  const [brands, setBrands] = useState([]);
  const [selectedBrand, setSelectedBrand] = useState(null);
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showBrandForm, setShowBrandForm] = useState(false);
  const [showAccountForm, setShowAccountForm] = useState(false);
  
  const [brandForm, setBrandForm] = useState({
    name: '',
    niche: '',
    target_audience: ''
  });
  
  const [accountForm, setAccountForm] = useState({
    platform: 'x',
    account_name: '',
    account_username: '',
    niche: '',
    target_audience: ''
  });

  useEffect(() => {
    if (currentWorkspace) {
      fetchBrands();
    }
  }, [currentWorkspace]);

  useEffect(() => {
    if (selectedBrand) {
      fetchAccounts(selectedBrand.id);
    }
  }, [selectedBrand]);

  const fetchBrands = async () => {
    setLoading(true);
    try {
      const response = await brandAPI.list(currentWorkspace);
      setBrands(response.data);
      if (response.data.length > 0 && !selectedBrand) {
        setSelectedBrand(response.data[0]);
      }
    } catch (error) {
      console.error('Fetch brands error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAccounts = async (brandId) => {
    try {
      const response = await brandAPI.accounts(brandId);
      setAccounts(response.data);
    } catch (error) {
      console.error('Fetch accounts error:', error);
    }
  };

  const handleCreateBrand = async (e) => {
    e.preventDefault();
    try {
      await brandAPI.create({
        ...brandForm,
        workspace_id: currentWorkspace
      });
      toast({ title: 'Başarılı', description: 'Marka oluşturuldu' });
      setShowBrandForm(false);
      setBrandForm({ name: '', niche: '', target_audience: '' });
      fetchBrands();
    } catch (error) {
      toast({ title: 'Hata', description: 'Marka oluşturulamadı', variant: 'destructive' });
    }
  };

  const handleCreateAccount = async (e) => {
    e.preventDefault();
    if (!selectedBrand) return;
    
    try {
      await brandAPI.createAccount(selectedBrand.id, {
        ...accountForm,
        brand_id: selectedBrand.id
      });
      toast({ title: 'Başarılı', description: 'Hesap eklendi' });
      setShowAccountForm(false);
      setAccountForm({
        platform: 'x',
        account_name: '',
        account_username: '',
        niche: '',
        target_audience: ''
      });
      fetchAccounts(selectedBrand.id);
    } catch (error) {
      toast({ title: 'Hata', description: 'Hesap eklenemedi', variant: 'destructive' });
    }
  };

  const handleMockConnect = async (accountId) => {
    try {
      await brandAPI.mockConnect(accountId);
      toast({ title: 'Başarılı', description: 'Hesap bağlandı (Mock)' });
      fetchAccounts(selectedBrand.id);
    } catch (error) {
      toast({ title: 'Hata', description: 'Bağlantı başarısız', variant: 'destructive' });
    }
  };

  const handleDisconnect = async (accountId) => {
    try {
      await brandAPI.disconnect(accountId);
      toast({ title: 'Başarılı', description: 'Bağlantı kesildi' });
      fetchAccounts(selectedBrand.id);
    } catch (error) {
      toast({ title: 'Hata', description: 'İşlem başarısız', variant: 'destructive' });
    }
  };

  const handleDeleteAccount = async (accountId) => {
    if (!window.confirm('Bu hesabı silmek istediğinize emin misiniz?')) return;
    try {
      await brandAPI.deleteAccount(accountId);
      toast({ title: 'Başarılı', description: 'Hesap silindi' });
      fetchAccounts(selectedBrand.id);
    } catch (error) {
      toast({ title: 'Hata', description: 'Silme başarısız', variant: 'destructive' });
    }
  };

  const getPlatformIcon = (platform) => {
    switch (platform) {
      case 'x': return <Twitter className="h-4 w-4" />;
      case 'instagram': return <Instagram className="h-4 w-4" />;
      case 'tiktok': return <Video className="h-4 w-4" />;
      default: return <Settings className="h-4 w-4" />;
    }
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{t('brands.title')}</h1>
          <p className="text-muted-foreground">Markalarınızı ve sosyal medya hesaplarınızı yönetin</p>
        </div>
        <Button onClick={() => setShowBrandForm(!showBrandForm)}>
          <Plus className="h-4 w-4 mr-2" />
          {t('brands.addBrand')}
        </Button>
      </div>

      {/* Create Brand Form */}
      {showBrandForm && (
        <Card className="border-primary">
          <CardHeader>
            <CardTitle>{t('brands.addBrand')}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreateBrand} className="space-y-4">
              <div className="grid md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('brands.name')}</label>
                  <Input
                    value={brandForm.name}
                    onChange={(e) => setBrandForm({ ...brandForm, name: e.target.value })}
                    placeholder="Marka adı"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('brands.niche')}</label>
                  <Input
                    value={brandForm.niche}
                    onChange={(e) => setBrandForm({ ...brandForm, niche: e.target.value })}
                    placeholder="Teknoloji, Haber, vb."
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('brands.targetAudience')}</label>
                  <Input
                    value={brandForm.target_audience}
                    onChange={(e) => setBrandForm({ ...brandForm, target_audience: e.target.value })}
                    placeholder="Gençler, Profesyoneller, vb."
                    required
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setShowBrandForm(false)}>
                  {t('common.cancel')}
                </Button>
                <Button type="submit">{t('common.save')}</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Brands List */}
        <div className="space-y-4">
          <h2 className="text-lg font-semibold">Markalar</h2>
          {loading ? (
            <div className="flex justify-center py-8">
              <Loader2 className="h-6 w-6 animate-spin" />
            </div>
          ) : brands.length === 0 ? (
            <Card>
              <CardContent className="py-8 text-center">
                <Building2 className="h-8 w-8 mx-auto text-muted-foreground mb-2" />
                <p className="text-sm text-muted-foreground">Henüz marka yok</p>
              </CardContent>
            </Card>
          ) : (
            brands.map((brand) => (
              <Card 
                key={brand.id}
                className={`cursor-pointer transition-colors ${
                  selectedBrand?.id === brand.id ? 'border-primary' : ''
                }`}
                onClick={() => setSelectedBrand(brand)}
              >
                <CardContent className="p-4">
                  <div className="flex items-center gap-3">
                    <div className="p-2 rounded-lg bg-primary/10">
                      <Building2 className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <h3 className="font-medium">{brand.name}</h3>
                      <p className="text-sm text-muted-foreground">{brand.niche}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))
          )}
        </div>

        {/* Accounts for Selected Brand */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">
              {selectedBrand ? `${selectedBrand.name} Hesapları` : 'Hesaplar'}
            </h2>
            {selectedBrand && (
              <Button onClick={() => setShowAccountForm(!showAccountForm)} size="sm">
                <Plus className="h-4 w-4 mr-2" />
                Hesap Ekle
              </Button>
            )}
          </div>

          {/* Create Account Form */}
          {showAccountForm && selectedBrand && (
            <Card className="border-primary">
              <CardContent className="p-4">
                <form onSubmit={handleCreateAccount} className="space-y-4">
                  <div className="grid md:grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Platform</label>
                      <select
                        value={accountForm.platform}
                        onChange={(e) => setAccountForm({ ...accountForm, platform: e.target.value })}
                        className="w-full h-10 rounded-md border border-input bg-background px-3"
                      >
                        <option value="x">X (Twitter)</option>
                        <option value="instagram">Instagram</option>
                        <option value="tiktok">TikTok</option>
                      </select>
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Hesap Adı</label>
                      <Input
                        value={accountForm.account_name}
                        onChange={(e) => setAccountForm({ ...accountForm, account_name: e.target.value })}
                        placeholder="Görünen ad"
                        required
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Kullanıcı Adı</label>
                      <Input
                        value={accountForm.account_username}
                        onChange={(e) => setAccountForm({ ...accountForm, account_username: e.target.value })}
                        placeholder="@kullaniciadi"
                        required
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Niş</label>
                      <Input
                        value={accountForm.niche}
                        onChange={(e) => setAccountForm({ ...accountForm, niche: e.target.value })}
                        placeholder="Teknoloji Haberleri"
                        required
                      />
                    </div>
                  </div>
                  <div className="flex justify-end gap-2">
                    <Button type="button" variant="outline" onClick={() => setShowAccountForm(false)}>
                      İptal
                    </Button>
                    <Button type="submit">Kaydet</Button>
                  </div>
                </form>
              </CardContent>
            </Card>
          )}

          {!selectedBrand ? (
            <Card>
              <CardContent className="py-12 text-center">
                <Building2 className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                <p className="text-muted-foreground">Marka seçin veya oluşturun</p>
              </CardContent>
            </Card>
          ) : accounts.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center">
                <Twitter className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                <p className="text-muted-foreground">Bu markaya ait hesap yok</p>
                <p className="text-sm text-muted-foreground mt-1">
                  Yukarıdaki butonu kullanarak hesap ekleyin
                </p>
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4">
              {accounts.map((account) => (
                <Card key={account.id}>
                  <CardContent className="p-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-4">
                        <div className={`p-3 rounded-lg ${
                          account.is_connected ? 'bg-green-500/10' : 'bg-muted'
                        }`}>
                          {getPlatformIcon(account.platform)}
                        </div>
                        <div>
                          <div className="flex items-center gap-2">
                            <h3 className="font-medium">{account.account_name}</h3>
                            <Badge variant={account.is_connected ? 'success' : 'secondary'}>
                              {account.is_connected ? 'Bağlı' : 'Bağlı Değil'}
                            </Badge>
                          </div>
                          <p className="text-sm text-muted-foreground">
                            @{account.account_username} • {account.platform}
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant="outline">
                          {t(`accounts.modes.${account.automation_mode}`)}
                        </Badge>
                        {account.is_connected ? (
                          <Button 
                            size="sm" 
                            variant="outline"
                            onClick={() => handleDisconnect(account.id)}
                          >
                            <LinkOff className="h-4 w-4 mr-1" />
                            Bağlantıyı Kes
                          </Button>
                        ) : (
                          <Button 
                            size="sm"
                            onClick={() => handleMockConnect(account.id)}
                          >
                            <Link className="h-4 w-4 mr-1" />
                            Bağla
                          </Button>
                        )}
                        <Button 
                          size="icon" 
                          variant="ghost" 
                          className="text-destructive"
                          onClick={() => handleDeleteAccount(account.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Brands;
