import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { MapPin, ShieldCheck, Star } from 'lucide-react';
import api from '../services/api';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

export const VendorPublicProfilePage: React.FC = () => {
  const { id } = useParams();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    api.get(`/public/vendors/${id}`).then((res) => setData(res.data));
  }, [id]);

  if (!data) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="py-20 text-center text-slate-500">Loading vendor profile...</div>
      </div>
    );
  }

  const { vendor, services, products } = data;
  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 space-y-8">
        <div className="card p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span className="text-xs font-bold text-brand-600">{vendor.business_category}</span>
              <h1 className="mt-1 text-3xl font-extrabold text-slate-900">{vendor.business_name}</h1>
              <p className="mt-1 text-sm text-slate-500">
                <MapPin className="inline h-4 w-4" /> {vendor.city}, {vendor.state} · Service Areas: {vendor.service_locations}
              </p>
            </div>
            <div className="flex items-center gap-3">
              {vendor.is_verified && (
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
                  <ShieldCheck className="h-4 w-4" /> Admin Verified
                </span>
              )}
              <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-700">
                <Star className="h-4 w-4 fill-amber-400 text-amber-400" /> {vendor.avg_rating.toFixed(1)} ({vendor.total_reviews})
              </span>
            </div>
          </div>
          <p className="mt-4 text-sm text-slate-700">{vendor.business_description}</p>
        </div>

        <section>
          <h2 className="text-xl font-bold text-slate-900">Services ({services.length})</h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-3">
            {services.map((s: any) => (
              <Link key={s.id} to={`/services/${s.id}`} className="card p-4 hover:shadow-md transition">
                <h3 className="font-bold text-slate-900">{s.name}</h3>
                <p className="mt-1 text-sm font-extrabold text-brand-600">&#8377;{s.starting_price.toLocaleString()}</p>
              </Link>
            ))}
          </div>
        </section>

        <section>
          <h2 className="text-xl font-bold text-slate-900">Rental Products ({products.length})</h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-3">
            {products.map((p: any) => (
              <Link key={p.id} to={`/rent-buy/${p.id}`} className="card p-4 hover:shadow-md transition">
                <h3 className="font-bold text-slate-900">{p.name}</h3>
                <p className="mt-1 text-sm font-extrabold text-brand-600">&#8377;{p.rental_price}/day</p>
              </Link>
            ))}
          </div>
        </section>
      </main>
      <Footer />
    </div>
  );
};
