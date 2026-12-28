import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Search, ShieldCheck } from 'lucide-react';
import api from '../services/api';
import { Category, RentalProduct } from '../types';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

export const RentAndBuyPage: React.FC = () => {
  const [products, setProducts] = useState<RentalProduct[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [q, setQ] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [city, setCity] = useState('');
  const [buyableOnly, setBuyableOnly] = useState(false);
  const [sort, setSort] = useState('popular');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/public/categories').then((res) => setCategories(res.data.rental_categories));
  }, []);

  const fetchProducts = async () => {
    setLoading(true);
    try {
      const params: any = { sort, buyable_only: buyableOnly };
      if (q) params.q = q;
      if (categoryId) params.category_id = categoryId;
      if (city) params.city = city;
      const res = await api.get('/public/products', { params });
      setProducts(res.data.products);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProducts();
  }, [categoryId, buyableOnly, sort]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6">
        <div>
          <span className="rounded-full bg-brand-50 px-3 py-1 text-xs font-bold text-brand-700">
            SEPARATE EQUIPMENT MARKETPLACE
          </span>
          <h1 className="mt-2 text-3xl font-extrabold text-slate-900">Rent &amp; Buy Event Equipment</h1>
          <p className="mt-1 text-sm text-slate-500">
            Chairs, tables, speakers, generators, tents, and lighting with live inventory checks.
          </p>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            fetchProducts();
          }}
          className="card mt-6 grid gap-3 p-4 sm:grid-cols-5"
        >
          <div className="sm:col-span-2 flex items-center gap-2 rounded-xl border border-slate-300 px-3">
            <Search className="h-4 w-4 text-slate-400" />
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search chairs, speakers, generators..." className="w-full py-2 text-sm focus:outline-none" />
          </div>
          <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="input-field">
            <option value="">All Equipment Categories</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <input value={city} onChange={(e) => setCity(e.target.value)} placeholder="City" className="input-field" />
          <button type="submit" className="btn-primary">Search</button>

          <div className="sm:col-span-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
            <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
              <input type="checkbox" checked={buyableOnly} onChange={(e) => setBuyableOnly(e.target.checked)} />
              Show items available for purchase
            </label>
            <select value={sort} onChange={(e) => setSort(e.target.value)} className="rounded-lg border border-slate-300 px-2.5 py-1 text-xs">
              <option value="popular">Most Popular</option>
              <option value="price_asc">Rental Price: Low to High</option>
              <option value="price_desc">Rental Price: High to Low</option>
              <option value="rating">Highest Rated</option>
            </select>
          </div>
        </form>

        {loading ? (
          <div className="py-16 text-center text-slate-500">Loading equipment...</div>
        ) : (
          <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {products.map((p) => (
              <Link key={p.id} to={`/rent-buy/${p.id}`} className="card overflow-hidden hover:shadow-md transition flex flex-col">
                <div className="h-48 bg-slate-100">
                  {p.images?.[0] ? (
                    <img src={p.images[0].image_url} alt={p.name} className="h-full w-full object-cover" />
                  ) : (
                    <div className="flex h-full items-center justify-center text-sm text-slate-400">No Image</div>
                  )}
                </div>
                <div className="flex flex-1 flex-col p-5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-brand-600">{p.category_name}</span>
                    {p.vendor_verified && (
                      <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700">
                        <ShieldCheck className="h-3.5 w-3.5" /> Verified
                      </span>
                    )}
                  </div>
                  <h3 className="mt-1 text-lg font-bold text-slate-900">{p.name}</h3>
                  <p className="text-xs text-slate-500">
                    <MapPin className="inline h-3 w-3" /> {p.city} · In Stock: {p.available_quantity}
                  </p>
                  <p className="mt-2 line-clamp-2 text-sm text-slate-600 flex-1">{p.description}</p>
                  <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
                    <div>
                      <span className="text-xs text-slate-500">Rent</span>
                      <p className="text-base font-extrabold text-slate-900">&#8377;{p.rental_price}/day</p>
                    </div>
                    {p.purchase_price && (
                      <div className="text-right">
                        <span className="text-xs text-slate-500">Buy</span>
                        <p className="text-sm font-bold text-emerald-700">&#8377;{p.purchase_price}</p>
                      </div>
                    )}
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
