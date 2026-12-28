import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { MapPin, Search, ShieldCheck, Star } from 'lucide-react';
import api from '../services/api';
import { Category, Service } from '../types';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

export const ExploreServicesPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [services, setServices] = useState<Service[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [eventTypes, setEventTypes] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  const [q, setQ] = useState(searchParams.get('q') || '');
  const [categoryId, setCategoryId] = useState(searchParams.get('category_id') || '');
  const [eventType, setEventType] = useState(searchParams.get('event_type') || '');
  const [city, setCity] = useState(searchParams.get('city') || '');
  const [maxPrice, setMaxPrice] = useState('');
  const [sort, setSort] = useState('popular');

  useEffect(() => {
    api.get('/public/categories').then((res) => {
      setCategories(res.data.service_categories);
      setEventTypes(res.data.event_types);
    });
  }, []);

  const fetchServices = async () => {
    setLoading(true);
    try {
      const params: any = { sort };
      if (q) params.q = q;
      if (categoryId) params.category_id = categoryId;
      if (eventType) params.event_type = eventType;
      if (city) params.city = city;
      if (maxPrice) params.max_price = maxPrice;
      const res = await api.get('/public/services', { params });
      setServices(res.data.services);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchServices();
  }, [categoryId, eventType, sort]);

  const handleFilterSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const next = new URLSearchParams();
    if (q) next.set('q', q);
    if (categoryId) next.set('category_id', categoryId);
    if (eventType) next.set('event_type', eventType);
    if (city) next.set('city', city);
    setSearchParams(next);
    fetchServices();
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
          <div>
            <h1 className="text-3xl font-extrabold text-slate-900">Explore Event Services</h1>
            <p className="mt-1 text-sm text-slate-500">Discover verified caterers, decorators, photographers, halls, and more</p>
          </div>
          <Link to="/compare" className="btn-secondary">Compare Vendors</Link>
        </div>

        {/* Filters */}
        <form onSubmit={handleFilterSubmit} className="card mt-6 grid gap-3 p-4 sm:grid-cols-6">
          <div className="sm:col-span-2 flex items-center gap-2 rounded-xl border border-slate-300 px-3">
            <Search className="h-4 w-4 text-slate-400" />
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search service or vendor..."
              className="w-full py-2 text-sm focus:outline-none"
            />
          </div>
          <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="input-field">
            <option value="">All Categories</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <select value={eventType} onChange={(e) => setEventType(e.target.value)} className="input-field">
            <option value="">All Event Types</option>
            {eventTypes.map((et) => <option key={et} value={et}>{et}</option>)}
          </select>
          <input value={city} onChange={(e) => setCity(e.target.value)} placeholder="City" className="input-field" />
          <button type="submit" className="btn-primary">Apply Filters</button>

          <div className="sm:col-span-6 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
            <div className="flex items-center gap-2">
              <label className="text-xs font-medium text-slate-600">Max Price (&#8377;):</label>
              <input
                type="number"
                value={maxPrice}
                onChange={(e) => setMaxPrice(e.target.value)}
                placeholder="Any"
                className="w-28 rounded-lg border border-slate-300 px-2.5 py-1 text-xs"
              />
            </div>
            <div className="flex items-center gap-2">
              <label className="text-xs font-medium text-slate-600">Sort by:</label>
              <select value={sort} onChange={(e) => setSort(e.target.value)} className="rounded-lg border border-slate-300 px-2.5 py-1 text-xs">
                <option value="popular">Most Popular</option>
                <option value="rating">Highest Rated</option>
                <option value="price_asc">Price: Low to High</option>
                <option value="price_desc">Price: High to Low</option>
                <option value="newest">Newest Listings</option>
              </select>
            </div>
          </div>
        </form>

        {/* Results */}
        {loading ? (
          <div className="py-16 text-center text-slate-500">Loading services...</div>
        ) : services.length === 0 ? (
          <div className="card mt-8 p-12 text-center">
            <p className="text-lg font-semibold text-slate-700">No services matched your filters</p>
            <p className="mt-1 text-sm text-slate-500">Try clearing your city or price filter.</p>
          </div>
        ) : (
          <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {services.map((s) => (
              <Link key={s.id} to={`/services/${s.id}`} className="card overflow-hidden hover:shadow-md transition flex flex-col">
                <div className="h-48 bg-slate-100">
                  {s.images?.[0] ? (
                    <img src={s.images[0].image_url} alt={s.name} className="h-full w-full object-cover" />
                  ) : (
                    <div className="flex h-full items-center justify-center text-sm text-slate-400">No Image</div>
                  )}
                </div>
                <div className="flex flex-1 flex-col p-5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-brand-600">{s.category_name}</span>
                    {s.vendor_verified && (
                      <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700">
                        <ShieldCheck className="h-3.5 w-3.5" /> Verified
                      </span>
                    )}
                  </div>
                  <h3 className="mt-1 text-lg font-bold text-slate-900">{s.name}</h3>
                  <p className="text-xs font-medium text-slate-500">by {s.vendor_name}</p>
                  <p className="mt-2 line-clamp-2 text-sm text-slate-600 flex-1">{s.description}</p>
                  <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
                    <div>
                      <span className="text-xs text-slate-500">Starting at</span>
                      <p className="text-base font-extrabold text-slate-900">&#8377;{s.starting_price.toLocaleString()}</p>
                    </div>
                    <div className="text-right text-xs text-slate-500">
                      <span className="inline-flex items-center gap-1 font-semibold text-slate-800">
                        <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" /> {s.avg_rating.toFixed(1)}
                      </span>
                      <p className="flex items-center gap-1 mt-0.5"><MapPin className="h-3 w-3" /> {s.city}</p>
                    </div>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
      <Footer />
    </div>
  );
};
