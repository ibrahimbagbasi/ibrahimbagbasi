import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Clock } from 'lucide-react';
import { Button } from '../components/ui/button';
import { formatCurrency } from '../utils/formatters';
import api from '../api';
import { toast } from 'sonner';

export default function Services() {
  const { t } = useTranslation();
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchServices();
  }, []);

  const fetchServices = async () => {
    try {
      const response = await api.get('/services');
      setServices(response.data);
    } catch (error) {
      toast.error(t('errors.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const categories = ['all', ...new Set(services.map(s => s.category))];
  const filteredServices = filter === 'all' ? services : services.filter(s => s.category === filter);

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 border-b border-border/10 backdrop-blur-md bg-background/80">
        <div className="px-6 md:px-12 lg:px-24 py-4 flex justify-between items-center">
          <Link to="/" className="text-2xl font-heading font-light tracking-tight">{t('common.salon')}</Link>
          <div className="flex gap-6 items-center">
            <Link to="/auth" className="text-sm uppercase tracking-widest hover:text-accent transition-colors">
              {t('nav.signIn')}
            </Link>
            <Link to="/book">
              <Button className="bg-primary text-primary-foreground h-12 px-8 rounded-full text-sm uppercase tracking-widest">
                {t('nav.bookNow')}
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      <div className="pt-32 pb-24 px-6 md:px-12 lg:px-24">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-5xl md:text-7xl font-heading font-light tracking-tight mb-8">{t('services.title')}</h1>
          
          {/* Filter */}
          <div className="flex gap-4 mb-12 overflow-x-auto" data-testid="service-filter">
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setFilter(cat)}
                className={`px-6 py-2 text-sm uppercase tracking-widest transition-colors ${
                  filter === cat
                    ? 'bg-primary text-primary-foreground'
                    : 'bg-secondary text-foreground hover:bg-muted'
                } rounded-full`}
                data-testid={`filter-${cat}`}
              >
                {cat === 'all' ? t('services.all') : cat}
              </button>
            ))}
          </div>

          {/* Services Grid */}
          {loading ? (
            <div className="text-center py-12">{t('common.loading')}</div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {filteredServices.map((service) => (
                <div
                  key={service.id}
                  className="group relative overflow-hidden border border-border/50 bg-white p-8 hover:border-accent/50 transition-colors duration-500"
                  data-testid={`service-${service.id}`}
                >
                  <div className="mb-4">
                    <span className="text-xs uppercase tracking-[0.2em] font-medium text-muted-foreground">
                      {service.category}
                    </span>
                  </div>
                  <h3 className="text-2xl md:text-3xl font-heading font-normal mb-4">{service.name}</h3>
                  <p className="text-base leading-relaxed text-muted-foreground mb-6">
                    {service.description}
                  </p>
                  <div className="flex items-center gap-6 mb-6">
                    <div className="flex items-center gap-2 text-sm text-muted-foreground">
                      <Clock className="w-4 h-4" strokeWidth={1.5} />
                      {service.durationMin} {t('common.minutes')}
                    </div>
                    <div className="flex items-center gap-2 text-lg font-medium text-accent">
                      {formatCurrency(service.price)}
                    </div>
                  </div>
                  <Link to={`/book?service=${service.id}`}>
                    <Button
                      className="w-full bg-primary text-primary-foreground hover:bg-primary/90 h-12 rounded-full text-sm uppercase tracking-widest"
                      data-testid={`book-service-${service.id}`}
                    >
                      {t('services.bookService')}
                    </Button>
                  </Link>
                </div>
              ))}
            </div>
          )}</div>
      </div>
    </div>
  );
}
