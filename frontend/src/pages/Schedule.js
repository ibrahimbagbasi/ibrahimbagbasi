import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../contexts/AuthContext';
import { scheduleAPI, contentAPI, brandAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import { toast } from '../hooks/use-toast';
import {
  Calendar, Clock, Send, XCircle, RefreshCw, Loader2,
  CheckCircle, AlertTriangle, Play
} from 'lucide-react';

const Schedule = () => {
  const { t } = useTranslation();
  const { currentWorkspace } = useAuth();
  const [queue, setQueue] = useState([]);
  const [logs, setLogs] = useState([]);
  const [posts, setPosts] = useState([]);
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [publishing, setPublishing] = useState(false);
  const [activeTab, setActiveTab] = useState('queue');
  
  // Schedule form
  const [selectedPost, setSelectedPost] = useState('');
  const [selectedAccount, setSelectedAccount] = useState('');
  const [scheduleTime, setScheduleTime] = useState('');

  useEffect(() => {
    if (currentWorkspace) {
      fetchData();
    }
  }, [currentWorkspace]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [queueRes, logsRes, postsRes, accountsRes] = await Promise.all([
        scheduleAPI.queue(currentWorkspace),
        scheduleAPI.logs(currentWorkspace),
        contentAPI.posts(currentWorkspace, 'generated'),
        brandAPI.workspaceAccounts(currentWorkspace)
      ]);
      setQueue(queueRes.data);
      setLogs(logsRes.data);
      setPosts(postsRes.data);
      setAccounts(accountsRes.data);
    } catch (error) {
      console.error('Fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSchedule = async () => {
    if (!selectedPost || !selectedAccount || !scheduleTime) {
      toast({ title: 'Uyarı', description: 'Tüm alanları doldurun', variant: 'destructive' });
      return;
    }
    
    try {
      await scheduleAPI.create({
        post_id: selectedPost,
        account_id: selectedAccount,
        scheduled_at: new Date(scheduleTime).toISOString()
      });
      toast({ title: 'Başarılı', description: 'Post zamanlandı' });
      setSelectedPost('');
      setSelectedAccount('');
      setScheduleTime('');
      fetchData();
    } catch (error) {
      toast({ 
        title: 'Hata', 
        description: error.response?.data?.detail || 'Zamanlama başarısız', 
        variant: 'destructive' 
      });
    }
  };

  const handleAutoSchedule = async () => {
    if (!selectedPost || !selectedAccount) {
      toast({ title: 'Uyarı', description: 'Post ve hesap seçin', variant: 'destructive' });
      return;
    }
    
    try {
      const response = await scheduleAPI.autoSchedule(selectedPost, selectedAccount);
      toast({ 
        title: 'Başarılı', 
        description: `${new Date(response.data.scheduled_at).toLocaleString('tr-TR')} tarihine zamanlandı`
      });
      setSelectedPost('');
      setSelectedAccount('');
      fetchData();
    } catch (error) {
      toast({ title: 'Hata', description: 'Otomatik zamanlama başarısız', variant: 'destructive' });
    }
  };

  const handleCancel = async (scheduleId) => {
    try {
      await scheduleAPI.cancel(scheduleId);
      toast({ title: 'Başarılı', description: 'Zamanlama iptal edildi' });
      fetchData();
    } catch (error) {
      toast({ title: 'Hata', description: 'İptal başarısız', variant: 'destructive' });
    }
  };

  const handleRunPublishCycle = async () => {
    setPublishing(true);
    try {
      const response = await scheduleAPI.runPublishCycle();
      toast({ 
        title: 'Yayınlama Döngüsü Tamamlandı', 
        description: `İşlenen: ${response.data.processed}, Başarılı: ${response.data.success}, Başarısız: ${response.data.failed}`
      });
      fetchData();
    } catch (error) {
      toast({ title: 'Hata', description: 'Yayınlama başarısız', variant: 'destructive' });
    } finally {
      setPublishing(false);
    }
  };

  const getStatusBadge = (status) => {
    const config = {
      pending: { variant: 'secondary', icon: Clock },
      processing: { variant: 'info', icon: RefreshCw },
      completed: { variant: 'success', icon: CheckCircle },
      failed: { variant: 'destructive', icon: AlertTriangle },
      cancelled: { variant: 'outline', icon: XCircle }
    };
    const c = config[status] || config.pending;
    return (
      <Badge variant={c.variant} className="gap-1">
        <c.icon className="h-3 w-3" />
        {t(`schedule.status.${status}`) || status}
      </Badge>
    );
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{t('schedule.title')}</h1>
          <p className="text-muted-foreground">Postlarınızı zamanlayın ve yayınlayın</p>
        </div>
        <div className="flex gap-2">
          <Button onClick={fetchData} variant="outline" size="sm">
            <RefreshCw className="h-4 w-4 mr-2" />
            {t('common.refresh')}
          </Button>
          <Button onClick={handleRunPublishCycle} disabled={publishing}>
            {publishing ? (
              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
            ) : (
              <Play className="h-4 w-4 mr-2" />
            )}
            Yayınla
          </Button>
        </div>
      </div>

      {/* Schedule Form */}
      <Card className="border-primary">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Calendar className="h-5 w-5" />
            Yeni Zamanlama
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-5 gap-4">
            <div className="space-y-2 md:col-span-2">
              <label className="text-sm font-medium">Post</label>
              <select
                value={selectedPost}
                onChange={(e) => setSelectedPost(e.target.value)}
                className="w-full h-10 rounded-md border border-input bg-background px-3"
              >
                <option value="">Post seçin...</option>
                {posts.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.hook_line?.substring(0, 40) || p.main_text?.substring(0, 40)}...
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
                    @{a.account_username}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Zaman</label>
              <Input
                type="datetime-local"
                value={scheduleTime}
                onChange={(e) => setScheduleTime(e.target.value)}
              />
            </div>
            <div className="flex items-end gap-2">
              <Button onClick={handleSchedule} className="flex-1">
                <Clock className="h-4 w-4 mr-1" />
                Zamanla
              </Button>
              <Button onClick={handleAutoSchedule} variant="outline">
                Auto
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Tabs */}
      <div className="flex gap-2 border-b">
        <button
          onClick={() => setActiveTab('queue')}
          className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
            activeTab === 'queue' 
              ? 'border-primary text-primary' 
              : 'border-transparent text-muted-foreground hover:text-foreground'
          }`}
        >
          {t('schedule.queue')} ({queue.length})
        </button>
        <button
          onClick={() => setActiveTab('logs')}
          className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
            activeTab === 'logs' 
              ? 'border-primary text-primary' 
              : 'border-transparent text-muted-foreground hover:text-foreground'
          }`}
        >
          {t('schedule.logs')} ({logs.length})
        </button>
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
        </div>
      ) : activeTab === 'queue' ? (
        queue.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center">
              <Calendar className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
              <p className="text-muted-foreground">{t('common.noData')}</p>
              <p className="text-sm text-muted-foreground mt-1">
                Yukarıdaki formu kullanarak zamanlama oluşturun
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-3">
            {queue.map((item) => (
              <Card key={item.id}>
                <CardContent className="p-4 flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className="text-center">
                      <p className="text-2xl font-bold">
                        {new Date(item.scheduled_at).getDate()}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {new Date(item.scheduled_at).toLocaleDateString('tr-TR', { month: 'short' })}
                      </p>
                    </div>
                    <div>
                      <p className="font-medium">
                        {new Date(item.scheduled_at).toLocaleTimeString('tr-TR', { 
                          hour: '2-digit', 
                          minute: '2-digit' 
                        })}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        Öncelik: {item.priority}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    {getStatusBadge(item.status)}
                    {item.status === 'pending' && (
                      <Button 
                        size="sm" 
                        variant="ghost" 
                        className="text-destructive"
                        onClick={() => handleCancel(item.id)}
                      >
                        <XCircle className="h-4 w-4" />
                      </Button>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )
      ) : (
        logs.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center">
              <Send className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
              <p className="text-muted-foreground">Henüz yayın logu yok</p>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-3">
            {logs.map((log) => (
              <Card key={log.id}>
                <CardContent className="p-4 flex items-center justify-between">
                  <div>
                    <div className="flex items-center gap-2">
                      {getStatusBadge(log.status)}
                      <Badge variant="outline">{log.platform}</Badge>
                    </div>
                    {log.platform_post_url && (
                      <a 
                        href={log.platform_post_url} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="text-sm text-primary hover:underline mt-1 block"
                      >
                        {log.platform_post_url}
                      </a>
                    )}
                    {log.error_message && (
                      <p className="text-sm text-destructive mt-1">{log.error_message}</p>
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground">
                    {new Date(log.published_at).toLocaleString('tr-TR')}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        )
      )}
    </div>
  );
};

export default Schedule;
