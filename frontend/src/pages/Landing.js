import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Calendar, Clock, Users, Star, ArrowRight } from 'lucide-react';
import { Button } from '../components/ui/button';

export default function Landing() {
  const { t } = useTranslation();

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 border-b border-border/10 backdrop-blur-md bg-background/80">
        <div className="px-6 md:px-12 lg:px-24 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-heading font-light tracking-tight">{t('common.salon')}</h1>
          <div className="flex gap-6 items-center">
            <Link to="/services" className="text-sm uppercase tracking-widest hover:text-accent transition-colors">
              {t('nav.services')}
            </Link>
            <Link to="/book" data-testid="book-now-nav-btn">
              <Button className="bg-primary text-primary-foreground hover:bg-primary/90 h-12 px-8 rounded-full text-sm uppercase tracking-widest">
                {t('nav.bookNow')}
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-32 pb-24 md:py-32 px-6 md:px-12 lg:px-24">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-center">
            <div className="md:col-span-7">
              <h1 className="text-5xl md:text-7xl font-heading font-light tracking-tight leading-[0.9] mb-6" style={{ whiteSpace: 'pre-line' }}>
                {t('landing.hero.title')}
              </h1>
              <p className="text-lg md:text-xl font-light leading-relaxed text-muted-foreground mb-8">
                {t('landing.hero.subtitle')}
              </p>
              <div className="flex gap-4">
                <Link to="/book" data-testid="get-started-btn">
                  <Button className="bg-primary text-primary-foreground hover:bg-primary/90 h-12 px-8 rounded-full text-sm uppercase tracking-widest transition-all duration-300 hover:scale-105">
                    {t('landing.hero.getStarted')} <ArrowRight className="ml-2 w-4 h-4" />
                  </Button>
                </Link>
                <Link to="/services">
                  <Button variant="outline" className="border-primary text-primary hover:bg-primary hover:text-primary-foreground h-12 px-8 rounded-full text-sm uppercase tracking-widest transition-all duration-300">
                    {t('landing.hero.viewServices')}
                  </Button>
                </Link>
              </div>
            </div>
            <div className="md:col-span-5">
              <img
                src="https://images.unsplash.com/photo-1759134155377-4207d89b39ec?crop=entropy&cs=srgb&fm=jpg&q=85"
                alt="Salon interior"
                className="w-full h-[400px] object-cover"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-24 md:py-32 px-6 md:px-12 lg:px-24 bg-secondary/30">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl md:text-5xl font-heading font-light tracking-tight text-center mb-16">{t('landing.features.title')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white p-8 border-l-2 border-transparent hover:border-accent transition-all duration-300" data-testid="feature-booking">
              <Calendar className="w-8 h-8 mb-4 text-accent" strokeWidth={1.5} />
              <h3 className="text-2xl md:text-3xl font-heading font-normal mb-4">{t('landing.features.easyBooking.title')}</h3>
              <p className="text-base font-normal leading-relaxed text-muted-foreground">
                {t('landing.features.easyBooking.description')}
              </p>
            </div>
            <div className="bg-white p-8 border-l-2 border-transparent hover:border-accent transition-all duration-300" data-testid="feature-professionals">
              <Users className="w-8 h-8 mb-4 text-accent" strokeWidth={1.5} />
              <h3 className="text-2xl md:text-3xl font-heading font-normal mb-4">{t('landing.features.expertStaff.title')}</h3>
              <p className="text-base font-normal leading-relaxed text-muted-foreground">
                {t('landing.features.expertStaff.description')}
              </p>
            </div>
            <div className="bg-white p-8 border-l-2 border-transparent hover:border-accent transition-all duration-300" data-testid="feature-rewards">
              <Star className="w-8 h-8 mb-4 text-accent" strokeWidth={1.5} />
              <h3 className="text-2xl md:text-3xl font-heading font-normal mb-4">{t('landing.features.loyaltyRewards.title')}</h3>
              <p className="text-base font-normal leading-relaxed text-muted-foreground">
                {t('landing.features.loyaltyRewards.description')}
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 md:py-32 px-6 md:px-12 lg:px-24">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl md:text-5xl font-heading font-light tracking-tight mb-6">
            {t('landing.cta.title')}
          </h2>
          <p className="text-lg md:text-xl font-light leading-relaxed text-muted-foreground mb-8">
            {t('landing.cta.subtitle')}
          </p>
          <Link to="/book" data-testid="book-appointment-cta">
            <Button className="bg-primary text-primary-foreground hover:bg-primary/90 h-12 px-8 rounded-full text-sm uppercase tracking-widest transition-all duration-300 hover:scale-105">
              {t('landing.cta.bookAppointment')} <ArrowRight className="ml-2 w-4 h-4" />
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-12 px-6 md:px-12 lg:px-24">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div>
              <h3 className="text-2xl font-heading font-light mb-4">{t('common.salon')}</h3>
              <p className="text-sm text-muted-foreground">{t('landing.hero.subtitle')}</p>
            </div>
            <div>
              <h4 className="text-sm uppercase tracking-widest font-medium mb-4">{t('landing.footer.hours')}</h4>
              <p className="text-sm text-muted-foreground">{t('landing.footer.weekdays')}</p>
              <p className="text-sm text-muted-foreground">{t('landing.footer.saturday')}</p>
            </div>
            <div>
              <h4 className="text-sm uppercase tracking-widest font-medium mb-4">{t('landing.footer.contact')}</h4>
              <p className="text-sm text-muted-foreground">{t('landing.footer.location')}</p>
              <p className="text-sm text-muted-foreground">info@salon.com</p>
            </div>
          </div>
          <div className="mt-8 pt-8 border-t border-border text-center text-sm text-muted-foreground">
            {t('landing.footer.copyright')}
          </div>
        </div>
      </footer>
    </div>
  );
}
