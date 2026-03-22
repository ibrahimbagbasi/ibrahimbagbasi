import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { contentAPI, storyAPI, brandAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { toast } from '../hooks/use-toast';
import {
  FileText, Image, Volume2, Wand2, Loader2, Send, RefreshCw,
  Twitter, ChevronDown
} from 'lucide-react';

const Content = () => {
  const { t } = useTranslation();
  const { currentWorkspace } = useAuth();
  const [posts, setPosts] = useState([]);
  const [clusters, setClusters] = useState([]);
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [selectedCluster, setSelectedCluster] = useState('');
  const [selectedAccount, setSelectedAccount] = useState('');
  const [postType, setPostType] = useState('single');

  useEffect(() => {
    if (currentWorkspace) {
      fetchData();
    }
  }, [currentWorkspace]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [postsRes, clustersRes, accountsRes] = await Promise.all([
        contentAPI.posts(currentWorkspace),
        storyAPI.clusters(currentWorkspace, null, 'verified'),
        brandAPI.workspaceAccounts(currentWorkspace)
      ]);
      setPosts(postsRes.data);
      setClusters(clustersRes.data);
      setAccounts(accountsRes.data);
    } catch (error) {
      console.error('Fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGeneratePost = async () => {
    if (!selectedCluster || !selectedAccount) {
      toast({ title: 'Uyarı', description: 'Küme ve hesap seçin', variant: 'destructive' });
      return;
    }
    
    setGenerating(true);
    try {
      const response = await contentAPI.generatePost({
        cluster_id: selectedCluster,
        account_id: selectedAccount,
        post_type: postType
      });
      toast({ title: 'Başarılı', description: 'Post üretildi' });
      fetchData();
    } catch (error) {
      toast({ 
        title: 'Hata', 
        description: error.response?.data?.detail || 'Post üretilemedi', 
        variant: 'destructive' 
      });
    } finally {
      setGenerating(false);
    }
  };

  const handleGenerateImage = async (clusterId) => {
    try {
      await contentAPI.generateImage({ cluster_id: clusterId });
      toast({ title: 'Başarılı', description: 'Görsel üretildi' });
    } catch (error) {
      toast({ title: 'Hata', description: 'Görsel üretilemedi', variant: 'destructive' });
    }
  };

  const getStatusBadge = (status) => {
    const variants = {
      generated: 'info',
      scheduled: 'warning',
      published: 'success',
      failed: 'destructive'
    };
    return <Badge variant={variants[status] || 'secondary'}>{status}</Badge>;
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{t('content.title')}</h1>
          <p className="text-muted-foreground">AI ile içerik üretin ve yönetin</p>
        </div>
        <Button onClick={fetchData} variant="outline" size="sm">
          <RefreshCw className="h-4 w-4 mr-2" />
          {t('common.refresh')}
        </Button>
      </div>

      {/* Generate Post Form */}
      <Card className="border-primary">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Wand2 className="h-5 w-5" />
            Post Üret
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-4 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Haber Kümesi</label>
              <select
                value={selectedCluster}
                onChange={(e) => setSelectedCluster(e.target.value)}
                className="w-full h-10 rounded-md border border-input bg-background px-3"
              >
                <option value="">Küme seçin...</option>
                {clusters.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.title.substring(0, 50)}...
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Hesap</label>
              <select
                value={selectedAccount}
                onChange={(e) => setSelectedAccount(e.target.value)}
                className="w-full h-10 rounded-md border border-input bg-background px-3"
              >
                <option value="">Hesap seçin...</option>
                {accounts.map((a) => (
                  <option key={a.id} value={a.id}>
                    @{a.account_username} ({a.platform})
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Post Tipi</label>
              <select
                value={postType}
                onChange={(e) => setPostType(e.target.value)}
                className="w-full h-10 rounded-md border border-input bg-background px-3"
              >
                <option value="single">Tekli Post</option>
                <option value="thread">Thread</option>
              </select>
            </div>
            <div className="flex items-end">
              <Button 
                onClick={handleGeneratePost} 
                disabled={generating || !selectedCluster || !selectedAccount}
                className="w-full"
              >
                {generating ? (
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                ) : (
                  <Wand2 className="h-4 w-4 mr-2" />
                )}
                Üret
              </Button>
            </div>
          </div>
          
          {clusters.length === 0 && (
            <p className="text-sm text-muted-foreground mt-4">
              Henüz doğrulanmış haber kümesi yok. Önce Haberler sayfasından kümeleri doğrulayın.
            </p>
          )}
          
          {accounts.length === 0 && (
            <p className="text-sm text-muted-foreground mt-4">
              Henüz bağlı hesap yok. Önce Markalar sayfasından hesap ekleyin.
            </p>
          )}
        </CardContent>
      </Card>

      {/* Posts List */}
      <div className="space-y-4">
        <h2 className="text-lg font-semibold">Üretilen Postlar</h2>
        
        {loading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
          </div>
        ) : posts.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center">
              <FileText className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
              <p className="text-muted-foreground">{t('common.noData')}</p>
              <p className="text-sm text-muted-foreground mt-1">
                Yukarıdaki formu kullanarak post üretin
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4">
            {posts.map((post) => (
              <Card key={post.id}>
                <CardContent className="p-4">
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <Twitter className="h-4 w-4 text-blue-500" />
                        <span className="text-sm font-medium">{post.platform}</span>
                        <Badge variant="outline">{post.post_type}</Badge>
                        {getStatusBadge(post.status)}
                      </div>
                      
                      <div className="bg-muted/50 rounded-lg p-3 mb-3">
                        <p className="text-sm font-medium text-primary mb-1">
                          {post.hook_line}
                        </p>
                        <p className="text-sm">{post.main_text}</p>
                        
                        {post.hashtags?.length > 0 && (
                          <div className="flex flex-wrap gap-1 mt-2">
                            {post.hashtags.map((tag, i) => (
                              <span key={i} className="text-xs text-primary">
                                #{tag}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                      
                      <div className="flex items-center gap-4 text-xs text-muted-foreground">
                        {post.scheduled_at && (
                          <span>Zamanlandı: {new Date(post.scheduled_at).toLocaleString('tr-TR')}</span>
                        )}
                        {post.published_at && (
                          <span>Yayınlandı: {new Date(post.published_at).toLocaleString('tr-TR')}</span>
                        )}
                        <span>Oluşturuldu: {new Date(post.created_at).toLocaleString('tr-TR')}</span>
                      </div>
                    </div>
                    
                    <div className="flex gap-2">
                      {post.status === 'generated' && (
                        <Button size="sm" asChild>
                          <a href={`/schedule?post=${post.id}`}>
                            <Send className="h-4 w-4 mr-1" />
                            Zamanla
                          </a>
                        </Button>
                      )}
                      <Button size="sm" variant="outline" onClick={() => handleGenerateImage(post.cluster_id)}>
                        <Image className="h-4 w-4 mr-1" />
                        Görsel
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
  );
};

export default Content;
