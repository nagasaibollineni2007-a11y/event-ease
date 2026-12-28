import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { Service } from '../types';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

export const CompareVendorsPage: React.FC = () => {
  const [allServices, setAllServices] = useState<Service[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [compared, setCompared] = useState<Service[]>([]);

  useEffect(() => {
    api.get('/public/services').then((res) => {
      setAllServices(res.data.services);
      const initial = res.data.services.slice(0, 3).map((s: Service) => s.id);
      setSelectedIds(initial);
    });
  }, []);

  useEffect(() => {
    if (selectedIds.length === 0) {
      setCompared([]);
      return;
    }
    api.get('/public/compare', { params: { service_ids: selectedIds.join(',') } }).then((res) => {
      setCompared(res.data.services);
    });
  }, [selectedIds]);

  const toggleId = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6">
        <h1 className="text-3xl font-extrabold text-slate-900">Compare Vendors &amp; Services</h1>
        <p className="mt-1 text-sm text-slate-500">Select up to 4 services to compare pricing, ratings, and coverage side-by-side.</p>

        <div className="mt-5 flex flex-wrap gap-2">
          {allServices.map((s) => (
            <button
              key={s.id}
              onClick={() => toggleId(s.id)}
              className={`rounded-full border px-3.5 py-1.5 text-xs font-semibold transition ${
                selectedIds.includes(s.id) ? 'border-brand-600 bg-brand-600 text-white' : 'border-slate-300 bg-white text-slate-700'
              }`}
            >
              {s.name} ({s.vendor_name})
            </button>
          ))}
        </div>

        {compared.length > 0 && (
          <div className="card mt-6 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50">
                <tr>
                  <th className="p-4 font-semibold text-slate-600">Attribute</th>
                  {compared.map((s) => (
                    <th key={s.id} className="p-4 font-bold text-slate-900">
                      <Link to={`/services/${s.id}`} className="hover:text-brand-600">{s.name}</Link>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                <tr><td className="p-4 font-medium text-slate-500">Vendor</td>{compared.map((s) => <td key={s.id} className="p-4">{s.vendor_name}</td>)}</tr>
                <tr><td className="p-4 font-medium text-slate-500">Category</td>{compared.map((s) => <td key={s.id} className="p-4">{s.category_name}</td>)}</tr>
                <tr><td className="p-4 font-medium text-slate-500">Starting Price</td>{compared.map((s) => <td key={s.id} className="p-4 font-bold">&#8377;{s.starting_price.toLocaleString()}</td>)}</tr>
                <tr><td className="p-4 font-medium text-slate-500">Rating</td>{compared.map((s) => <td key={s.id} className="p-4">{s.avg_rating.toFixed(1)} ★ ({s.total_reviews})</td>)}</tr>
                <tr><td className="p-4 font-medium text-slate-500">City &amp; Coverage</td>{compared.map((s) => <td key={s.id} className="p-4">{s.city} · {s.coverage_area}</td>)}</tr>
                <tr><td className="p-4 font-medium text-slate-500">Instant Booking</td>{compared.map((s) => <td key={s.id} className="p-4">{s.instant_booking ? 'Yes' : 'Request Only'}</td>)}</tr>
              </tbody>
            </table>
          </div>
        )}
      </main>
      <Footer />
    </div>
  );
};
