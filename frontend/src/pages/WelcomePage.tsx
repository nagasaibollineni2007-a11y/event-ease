import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Calendar,
  CheckCircle2,
  MapPin,
  Package,
  Search,
  ShieldCheck,
  Sparkles,
  Star,
} from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../contexts/LanguageContext';
import { Category, RentalProduct, Service, VendorProfile } from '../types';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

const DEMO_TESTIMONIALS = [
  {
    name: 'Sneha & Karthik (Demo)',
    event: 'Marriage & Reception · Hyderabad',
    quote: 'Booked our caterer, floral mandap, and 300 Chiavari chairs in one place. Transparent pricing made planning effortless.',
  },
  {
    name: 'Arvind Menon (Demo)',
    event: 'Corporate Tech Summit · Chennai',
    quote: 'The separate Rent & Buy section let us check exact speaker and generator availability before confirming.',
  },
  {
    name: 'Divya Reddy (Demo)',
    event: 'Housewarming · Bengaluru',
    quote: 'Loved the Event Planner checklist and budget tracker—kept every vendor task on schedule.',
  },
];

export const WelcomePage: React.FC = () => {
  const { t } = useLanguage();
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [eventType, setEventType] = useState('');
  const [city, setCity] = useState('');
  const [data, setData] = useState<{
    event_types: string[];
    service_categories: Category[];
    rental_categories: Category[];
    featured_vendors: VendorProfile[];
    popular_services: Service[];
    popular_products: RentalProduct[];
  } | null>(null);

  useEffect(() => {
    api.get('/public/landing').then((res) => setData(res.data)).catch(() => {});
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const params = new URLSearchParams();
    if (searchQuery) params.set('q', searchQuery);
    if (eventType) params.set('event_type', eventType);
    if (city) params.set('city', city);
    navigate(`/services?${params.toString()}`);
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-slate-900 via-slate-800 to-brand-900 text-white">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 sm:py-24">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-brand-200 backdrop-blur">
              <Sparkles className="h-3.5 w-3.5" />
              {t('tagline')}
            </span>
            <h1 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-5xl leading-tight">
              {t('hero.title')}
            </h1>
            <p className="mt-4 text-base text-slate-300 sm:text-lg">
              {t('hero.subtitle')}
            </p>
          </div>

          {/* Airbnb-style Search Bar */}
          <form
            onSubmit={handleSearch}
            className="mt-8 grid gap-2 rounded-2xl bg-white p-2.5 text-slate-900 shadow-xl sm:grid-cols-4"
          >
            <div className="flex items-center gap-2 rounded-xl px-3 py-2 bg-slate-50">
              <Search className="h-4 w-4 text-slate-400 shrink-0" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t('hero.searchPlaceholder')}
                className="w-full bg-transparent text-sm focus:outline-none"
              />
            </div>
            <div className="flex items-center gap-2 rounded-xl px-3 py-2 bg-slate-50">
              <Calendar className="h-4 w-4 text-slate-400 shrink-0" />
              <select
                value={eventType}
                onChange={(e) => setEventType(e.target.value)}
                className="w-full bg-transparent text-sm focus:outline-none"
              >
                <option value="">All Event Types</option>
                {(data?.event_types || []).map((et) => (
                  <option key={et} value={et}>{et}</option>
                ))}
              </select>
            </div>
            <div className="flex items-center gap-2 rounded-xl px-3 py-2 bg-slate-50">
              <MapPin className="h-4 w-4 text-slate-400 shrink-0" />
              <input
                type="text"
                value={city}
                onChange={(e) => setCity(e.target.value)}
                placeholder="City (e.g. Hyderabad)"
                className="w-full bg-transparent text-sm focus:outline-none"
              />
            </div>
            <button type="submit" className="btn-primary w-full py-3">
              {t('hero.searchBtn')}
            </button>
          </form>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link to="/services" className="inline-flex items-center gap-2 rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold hover:bg-white/20">
              Explore Services <ArrowRight className="h-4 w-4" />
            </Link>
            <Link to="/rent-buy" className="inline-flex items-center gap-2 rounded-xl bg-white/10 px-4 py-2 text-sm font-semibold hover:bg-white/20">
              <Package className="h-4 w-4" /> Explore Rental Products
            </Link>
          </div>
        </div>
      </section>

      {/* Popular Event Categories */}
      <section className="mx-auto w-full max-w-7xl px-4 py-12 sm:px-6">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-slate-900">Popular Event Categories</h2>
          <Link to="/services" className="text-sm font-semibold text-brand-600 hover:underline">
            View all
          </Link>
        </div>
        <div className="mt-5 flex flex-wrap gap-2.5">
          {(data?.event_types || []).map((et) => (
            <Link
              key={et}
              to={`/services?event_type=${encodeURIComponent(et)}`}
              className="rounded-full border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:border-brand-400 hover:text-brand-600 transition"
            >
              {et}
            </Link>
          ))}
        </div>
      </section>

      {/* Popular Service Categories */}
      <section className="mx-auto w-full max-w-7xl px-4 py-8 sm:px-6">
        <h2 className="text-2xl font-bold text-slate-900">Popular Service Categories</h2>
        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-6">
          {(data?.service_categories || []).map((cat) => (
            <Link
              key={cat.id}
              to={`/services?category_id=${cat.id}`}
              className="card p-4 text-center hover:border-brand-300 hover:shadow-md transition"
            >
              <p className="text-sm font-semibold text-slate-900">{cat.name}</p>
            </Link>
          ))}
        </div>
      </section>

      {/* Featured Vendors */}
      <section className="mx-auto w-full max-w-7xl px-4 py-10 sm:px-6">
        <h2 className="text-2xl font-bold text-slate-900">Featured Verified Vendors</h2>
        <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {(data?.featured_vendors || []).map((v) => (
            <Link key={v.id} to={`/vendors/${v.id}`} className="card p-5 hover:shadow-md transition">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="font-bold text-slate-900">{v.business_name}</h3>
                  <p className="text-xs font-medium text-brand-600">{v.business_category}</p>
                </div>
                {v.is_verified && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700">
                    <ShieldCheck className="h-3.5 w-3.5" /> Verified
                  </span>
                )}
              </div>
              <p className="mt-2 line-clamp-2 text-sm text-slate-600">{v.business_description}</p>
              <div className="mt-4 flex items-center justify-between text-xs text-slate-500">
                <span className="inline-flex items-center gap-1">
                  <MapPin className="h-3.5 w-3.5" /> {v.city}, {v.state}
                </span>
                <span className="inline-flex items-center gap-1 font-semibold text-slate-800">
                  <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                  {v.avg_rating.toFixed(1)} ({v.total_reviews})
                </span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Popular Rental Products */}
      <section className="mx-auto w-full max-w-7xl px-4 py-10 sm:px-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Popular Rental Products (Rent &amp; Buy)</h2>
            <p className="text-sm text-slate-500">Dedicated equipment marketplace with real-time inventory checks</p>
          </div>
          <Link to="/rent-buy" className="text-sm font-semibold text-brand-600 hover:underline">
            Explore Rent &amp; Buy
          </Link>
        </div>
        <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {(data?.popular_products || []).map((p) => (
            <Link key={p.id} to={`/rent-buy/${p.id}`} className="card overflow-hidden hover:shadow-md transition">
              <div className="h-44 bg-slate-100">
                {p.images?.[0] ? (
                  <img src={p.images[0].image_url} alt={p.name} className="h-full w-full object-cover" />
                ) : (
                  <div className="flex h-full items-center justify-center text-slate-400">No Image</div>
                )}
              </div>
              <div className="p-4">
                <span className="text-xs font-semibold text-brand-600">{p.category_name}</span>
                <h3 className="mt-1 font-bold text-slate-900">{p.name}</h3>
                <p className="mt-1 text-xs text-slate-500">{p.city} · Available: {p.available_quantity}</p>
                <div className="mt-3 flex items-center justify-between">
                  <span className="text-base font-extrabold text-slate-900">
                    &#8377;{p.rental_price}<span className="text-xs font-normal text-slate-500">/day</span>
                  </span>
                  {p.purchase_price && (
                    <span className="text-xs font-semibold text-emerald-700">Buy: &#8377;{p.purchase_price}</span>
                  )}
                </div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* How Event Ease Works & Benefits */}
      <section className="bg-white border-y border-slate-200 py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-center text-2xl font-bold text-slate-900">How Event Ease Works</h2>
          <div className="mt-8 grid gap-6 md:grid-cols-3">
            {[
              { step: '01', title: 'Discover & Compare', desc: 'Search verified services and rental equipment by event type, city, budget, and ratings.' },
              { step: '02', title: 'Book or Rent Securely', desc: 'Choose instant booking or request quotes with transparent deposits and delivery fees.' },
              { step: '03', title: 'Plan & Celebrate', desc: 'Manage checklists, budgets, vendor messages, and payments from your unified dashboard.' },
            ].map((item) => (
              <div key={item.step} className="rounded-2xl bg-slate-50 p-6 border border-slate-200/60">
                <span className="text-xs font-extrabold text-brand-600">STEP {item.step}</span>
                <h3 className="mt-2 text-lg font-bold text-slate-900">{item.title}</h3>
                <p className="mt-2 text-sm text-slate-600">{item.desc}</p>
              </div>
            ))}
          </div>

          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              'Admin-Verified Vendors',
              'Separate Rent & Buy Inventory',
              'Built-in Event & Budget Planner',
              'Transparent Pricing & Reviews',
            ].map((b) => (
              <div key={b} className="flex items-center gap-2.5 rounded-xl border border-slate-200 p-4">
                <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
                <span className="text-sm font-semibold text-slate-800">{b}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Customer Testimonials (Clearly Labelled Demo Data) */}
      <section className="mx-auto w-full max-w-7xl px-4 py-14 sm:px-6">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-slate-900">Customer Testimonials</h2>
          <span className="rounded-full bg-amber-50 border border-amber-200 px-3 py-1 text-xs font-semibold text-amber-700">
            Demo Data
          </span>
        </div>
        <div className="mt-6 grid gap-5 md:grid-cols-3">
          {DEMO_TESTIMONIALS.map((tItem) => (
            <div key={tItem.name} className="card p-6">
              <p className="text-sm text-slate-700 leading-relaxed">&ldquo;{tItem.quote}&rdquo;</p>
              <div className="mt-4 border-t border-slate-100 pt-3">
                <p className="text-sm font-bold text-slate-900">{tItem.name}</p>
                <p className="text-xs text-slate-500">{tItem.event}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <Footer />
    </div>
  );
};
