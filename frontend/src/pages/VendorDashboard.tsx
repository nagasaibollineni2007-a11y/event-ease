import React, { useEffect, useState } from 'react';
import { Route, Routes } from 'react-router-dom';
import {
  Bell,
  Briefcase,
  Calendar,
  DollarSign,
  HelpCircle,
  LayoutDashboard,
  MessageSquare,
  Package,
  PlusCircle,
  Star,
} from 'lucide-react';
import { QRCodeSVG } from 'qrcode.react';
import api from '../services/api';
import { DashboardShell, NavItem } from '../components/DashboardShell';
import { StatusBadge } from '../components/StatusBadge';
import { MessagesPanel, SupportTicketsPanel } from '../components/SharedPanels';
import { ImageUploader } from '../components/ImageUploader';

const NAV_ITEMS: NavItem[] = [
  { label: 'Dashboard Overview', path: '/vendor', icon: <LayoutDashboard className="h-4 w-4" /> },
  { label: 'Business Profile', path: '/vendor/profile', icon: <Briefcase className="h-4 w-4" /> },
  { label: 'My Services', path: '/vendor/services', icon: <Briefcase className="h-4 w-4" /> },
  { label: 'Add New Service', path: '/vendor/services/new', icon: <PlusCircle className="h-4 w-4" /> },
  { label: 'My Rental Products', path: '/vendor/products', icon: <Package className="h-4 w-4" /> },
  { label: 'Add Rental Product', path: '/vendor/products/new', icon: <PlusCircle className="h-4 w-4" /> },
  { label: 'Availability Calendar', path: '/vendor/availability', icon: <Calendar className="h-4 w-4" /> },
  { label: 'Booking Management', path: '/vendor/bookings', icon: <Calendar className="h-4 w-4" /> },
  { label: 'Customer Messages', path: '/vendor/messages', icon: <MessageSquare className="h-4 w-4" /> },
  { label: 'Reviews and Ratings', path: '/vendor/reviews', icon: <Star className="h-4 w-4" /> },
  { label: 'Revenue Summary', path: '/vendor/revenue', icon: <DollarSign className="h-4 w-4" /> },
  { label: 'Notifications', path: '/vendor/notifications', icon: <Bell className="h-4 w-4" /> },
  { label: 'Support', path: '/vendor/support', icon: <HelpCircle className="h-4 w-4" /> },
];

const VendorOverview: React.FC = () => {
  const [data, setData] = useState<any>(null);
  useEffect(() => { api.get('/vendor/overview').then((r) => setData(r.data)); }, []);
  if (!data) return <div className="text-sm text-slate-500">Loading vendor overview...</div>;

  return (
    <div className="space-y-6">
      {data.vendor.status !== 'APPROVED' && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          <strong>Account Status: {data.vendor.status}</strong> — Only approved vendors can publish public services and rental products.
          {data.vendor.rejection_reason && <p className="mt-1 text-xs">Note: {data.vendor.rejection_reason}</p>}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-3 lg:grid-cols-6">
        {[
          { label: 'Services', val: data.stats.total_services },
          { label: 'Rental Products', val: data.stats.total_products },
          { label: 'Pending Requests', val: data.stats.pending_requests },
          { label: 'Confirmed', val: data.stats.confirmed_bookings },
          { label: 'Completed', val: data.stats.completed_bookings },
          { label: 'Revenue', val: `₹${data.stats.total_revenue}` },
        ].map((s) => (
          <div key={s.label} className="card p-4">
            <p className="text-xs font-medium text-slate-500">{s.label}</p>
            <p className="mt-1 text-xl font-extrabold text-slate-900">{s.val}</p>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <h2 className="font-bold text-slate-900">Recent Bookings</h2>
        <div className="mt-3 space-y-2">
          {data.recent_bookings.map((b: any) => (
            <div key={b.id} className="flex items-center justify-between rounded-xl bg-slate-50 p-3 text-sm">
              <div>
                <p className="font-bold">{b.booking_code} — {b.customer_name}</p>
                <p className="text-xs text-slate-500">{b.event_type} · {b.event_date} · &#8377;{b.total_amount}</p>
              </div>
              <StatusBadge status={b.status} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const VendorServicesManager: React.FC<{ createOnly?: boolean }> = ({ createOnly }) => {
  const [services, setServices] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [form, setForm] = useState({
    name: '', description: '', category_id: '', starting_price: '', pricing_type: 'per_event',
    city: '', state: '', pincode: '', coverage_area: '', terms_and_conditions: '', instant_booking: false,
    image_urls: [] as string[],
  });
  const [editing, setEditing] = useState<any | null>(null);
  const [pkgForm, setPkgForm] = useState({ name: '', price: '', description: '' });
  const [error, setError] = useState('');
  const [msg, setMsg] = useState('');

  const load = () => {
    api.get('/vendor/services').then((r) => setServices(r.data.services));
    api.get('/public/categories').then((r) => setCategories(r.data.service_categories));
  };
  useEffect(() => { load(); }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      await api.post('/vendor/services', form);
      setMsg('Service published successfully!');
      setForm({ name: '', description: '', category_id: '', starting_price: '', pricing_type: 'per_event', city: '', state: '', pincode: '', coverage_area: '', terms_and_conditions: '', instant_booking: false, image_urls: [] });
      load();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not create service.');
    }
  };

  const saveEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editing) return;
    setError('');
    setMsg('');
    try {
      await api.put(`/vendor/services/${editing.id}`, {
        name: editing.name,
        category_id: editing.category_id,
        starting_price: editing.starting_price,
        pricing_type: editing.pricing_type,
        city: editing.city,
        state: editing.state,
        pincode: editing.pincode,
        coverage_area: editing.coverage_area,
        terms_and_conditions: editing.terms_and_conditions,
        description: editing.description,
        instant_booking: editing.instant_booking,
        is_available: editing.is_available,
        is_active: editing.is_active,
        image_urls: editing.image_urls ?? (editing.images || []).map((i: any) => i.image_url),
      });
      setMsg(`Saved changes to "${editing.name}".`);
      setEditing(null);
      load();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not update service.');
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={submit} className="card p-6 grid gap-3 sm:grid-cols-2">
        <h2 className="sm:col-span-2 text-lg font-bold">Add New Service</h2>
        {error && <div className="sm:col-span-2 rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}
        {msg && <div className="sm:col-span-2 rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{msg}</div>}
        <input required placeholder="Service Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-field" />
        <select required value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })} className="input-field">
          <option value="">Select Category</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <input type="number" required placeholder="Starting Price (INR)" value={form.starting_price} onChange={(e) => setForm({ ...form, starting_price: e.target.value })} className="input-field" />
        <select value={form.pricing_type} onChange={(e) => setForm({ ...form, pricing_type: e.target.value })} className="input-field">
          <option value="per_event">Per Event</option>
          <option value="per_day">Per Day</option>
          <option value="per_plate">Per Plate</option>
          <option value="per_hour">Per Hour</option>
        </select>
        <input required placeholder="Coverage Area" value={form.coverage_area} onChange={(e) => setForm({ ...form, coverage_area: e.target.value })} className="input-field" />
        <input required placeholder="City" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className="input-field" />
        <input required placeholder="State" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} className="input-field" />
        <input required placeholder="Pincode" value={form.pincode} onChange={(e) => setForm({ ...form, pincode: e.target.value })} className="input-field" />
        <input placeholder="Terms & Conditions (optional)" value={form.terms_and_conditions} onChange={(e) => setForm({ ...form, terms_and_conditions: e.target.value })} className="input-field sm:col-span-2" />
        <label className="flex items-center gap-2 text-sm sm:col-span-2">
          <input type="checkbox" checked={form.instant_booking} onChange={(e) => setForm({ ...form, instant_booking: e.target.checked })} />
          Enable Instant Booking
        </label>
        <textarea required rows={3} placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field sm:col-span-2" />
        <div className="sm:col-span-2">
          <p className="mb-1 text-xs font-semibold text-slate-600">Service Photos</p>
          <ImageUploader folder="services" imageUrls={form.image_urls} onChange={(urls) => setForm({ ...form, image_urls: urls })} />
        </div>
        <button type="submit" className="btn-primary sm:col-span-2">Publish Service</button>
      </form>

      {editing && (
        <div className="card border-brand-300 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900">Edit Service: {editing.name}</h3>
            <button onClick={() => setEditing(null)} className="text-xs font-semibold text-slate-500">Cancel</button>
          </div>
          <form onSubmit={saveEdit} className="grid gap-3 sm:grid-cols-2">
            <input required value={editing.name} onChange={(e) => setEditing({ ...editing, name: e.target.value })} placeholder="Service Name" className="input-field" />
            <select value={editing.category_id} onChange={(e) => setEditing({ ...editing, category_id: Number(e.target.value) })} className="input-field">
              {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <input type="number" required value={editing.starting_price} onChange={(e) => setEditing({ ...editing, starting_price: Number(e.target.value) })} placeholder="Starting Price" className="input-field" />
            <select value={editing.pricing_type} onChange={(e) => setEditing({ ...editing, pricing_type: e.target.value })} className="input-field">
              <option value="per_event">Per Event</option>
              <option value="per_day">Per Day</option>
              <option value="per_plate">Per Plate</option>
              <option value="per_hour">Per Hour</option>
            </select>
            <input required value={editing.coverage_area} onChange={(e) => setEditing({ ...editing, coverage_area: e.target.value })} placeholder="Coverage Area" className="input-field" />
            <input required value={editing.city} onChange={(e) => setEditing({ ...editing, city: e.target.value })} placeholder="City" className="input-field" />
            <input required value={editing.state} onChange={(e) => setEditing({ ...editing, state: e.target.value })} placeholder="State" className="input-field" />
            <input required value={editing.pincode} onChange={(e) => setEditing({ ...editing, pincode: e.target.value })} placeholder="Pincode" className="input-field" />
            <input value={editing.terms_and_conditions || ''} onChange={(e) => setEditing({ ...editing, terms_and_conditions: e.target.value })} placeholder="Terms & Conditions" className="input-field sm:col-span-2" />
            <textarea rows={3} value={editing.description} onChange={(e) => setEditing({ ...editing, description: e.target.value })} className="input-field sm:col-span-2" />
            <div className="flex flex-wrap gap-4 sm:col-span-2 text-sm">
              <label className="flex items-center gap-2"><input type="checkbox" checked={editing.instant_booking} onChange={(e) => setEditing({ ...editing, instant_booking: e.target.checked })} /> Instant Booking</label>
              <label className="flex items-center gap-2"><input type="checkbox" checked={editing.is_available} onChange={(e) => setEditing({ ...editing, is_available: e.target.checked })} /> Available</label>
              <label className="flex items-center gap-2"><input type="checkbox" checked={editing.is_active} onChange={(e) => setEditing({ ...editing, is_active: e.target.checked })} /> Active Listing</label>
            </div>
            <div className="sm:col-span-2">
              <p className="mb-1 text-xs font-semibold text-slate-600">Service Photos</p>
              <ImageUploader
                folder="services"
                imageUrls={editing.image_urls ?? (editing.images || []).map((i: any) => i.image_url)}
                onChange={(urls) => setEditing({ ...editing, image_urls: urls })}
              />
            </div>
            <button type="submit" className="btn-primary sm:col-span-2">Save Service Changes</button>
          </form>

          <div className="border-t pt-4 space-y-2">
            <h4 className="text-sm font-bold text-slate-800">Service Packages</h4>
            {(editing.packages || []).map((p: any) => (
              <div key={p.id} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-xs">
                <span><strong>{p.name}</strong> — &#8377;{p.price} ({p.description})</span>
                <button
                  type="button"
                  onClick={async () => {
                    await api.delete(`/vendor/services/${editing.id}/packages/${p.id}`);
                    setEditing({ ...editing, packages: editing.packages.filter((x: any) => x.id !== p.id) });
                    load();
                  }}
                  className="text-rose-600 font-semibold"
                >
                  Remove
                </button>
              </div>
            ))}
            <div className="grid gap-2 sm:grid-cols-4 pt-1">
              <input placeholder="Package Name" value={pkgForm.name} onChange={(e) => setPkgForm({ ...pkgForm, name: e.target.value })} className="input-field text-xs" />
              <input type="number" placeholder="Price" value={pkgForm.price} onChange={(e) => setPkgForm({ ...pkgForm, price: e.target.value })} className="input-field text-xs" />
              <input placeholder="Description" value={pkgForm.description} onChange={(e) => setPkgForm({ ...pkgForm, description: e.target.value })} className="input-field text-xs" />
              <button
                type="button"
                onClick={async () => {
                  if (!pkgForm.name || !pkgForm.price) return;
                  const res = await api.post(`/vendor/services/${editing.id}/packages`, pkgForm);
                  setEditing({ ...editing, packages: [...(editing.packages || []), res.data.package] });
                  setPkgForm({ name: '', price: '', description: '' });
                  load();
                }}
                className="btn-secondary text-xs"
              >
                Add Package
              </button>
            </div>
          </div>
        </div>
      )}

      {!createOnly && (
        <div className="card p-6 space-y-3">
          <h2 className="text-lg font-bold">My Services ({services.length})</h2>
          {services.map((s) => (
            <div key={s.id} className="flex flex-wrap items-center justify-between gap-2 border-b pb-3 text-sm">
              <div>
                <p className="font-bold">{s.name}</p>
                <p className="text-xs text-slate-500">{s.category_name} · &#8377;{s.starting_price} ({s.pricing_type}) · {s.city}</p>
              </div>
              <div className="flex items-center gap-3">
                <button onClick={() => setEditing(s)} className="btn-secondary text-xs">Edit Details &amp; Price</button>
                <button onClick={async () => { await api.delete(`/vendor/services/${s.id}`); load(); }} className="text-xs text-rose-600">Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const VendorProductsManager: React.FC<{ createOnly?: boolean }> = ({ createOnly }) => {
  const [products, setProducts] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [form, setForm] = useState({
    name: '', description: '', category_id: '', rental_price: '', purchase_price: '',
    security_deposit: '0', delivery_charge: '0', total_quantity: '10', city: '', state: '', pincode: '',
    image_urls: [] as string[],
  });
  const [editing, setEditing] = useState<any | null>(null);
  const [error, setError] = useState('');
  const [msg, setMsg] = useState('');

  const load = () => {
    api.get('/vendor/products').then((r) => setProducts(r.data.products));
    api.get('/public/categories').then((r) => setCategories(r.data.rental_categories));
  };
  useEffect(() => { load(); }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      await api.post('/vendor/products', form);
      setMsg('Rental product added.');
      setForm({ name: '', description: '', category_id: '', rental_price: '', purchase_price: '', security_deposit: '0', delivery_charge: '0', total_quantity: '10', city: '', state: '', pincode: '', image_urls: [] });
      load();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not add product.');
    }
  };

  const saveEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editing) return;
    setError('');
    setMsg('');
    try {
      await api.put(`/vendor/products/${editing.id}`, {
        name: editing.name,
        category_id: editing.category_id,
        rental_price: editing.rental_price,
        purchase_price: editing.purchase_price,
        security_deposit: editing.security_deposit,
        delivery_charge: editing.delivery_charge,
        min_rental_days: editing.min_rental_days,
        max_rental_days: editing.max_rental_days,
        total_quantity: editing.total_quantity,
        city: editing.city,
        state: editing.state,
        pincode: editing.pincode,
        damage_policy: editing.damage_policy,
        description: editing.description,
        pickup_available: editing.pickup_available,
        instant_booking: editing.instant_booking,
        is_active: editing.is_active,
        image_urls: editing.image_urls ?? (editing.images || []).map((i: any) => i.image_url),
      });
      setMsg(`Saved changes to "${editing.name}".`);
      setEditing(null);
      load();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not update product.');
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={submit} className="card p-6 grid gap-3 sm:grid-cols-3">
        <h2 className="sm:col-span-3 text-lg font-bold">Add Rental Product</h2>
        {error && <div className="sm:col-span-3 rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}
        {msg && <div className="sm:col-span-3 rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{msg}</div>}
        <input required placeholder="Product Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-field" />
        <select required value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })} className="input-field">
          <option value="">Select Category</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <input type="number" required placeholder="Rental Price/Day" value={form.rental_price} onChange={(e) => setForm({ ...form, rental_price: e.target.value })} className="input-field" />
        <input type="number" placeholder="Purchase Price (Optional)" value={form.purchase_price} onChange={(e) => setForm({ ...form, purchase_price: e.target.value })} className="input-field" />
        <input type="number" placeholder="Security Deposit" value={form.security_deposit} onChange={(e) => setForm({ ...form, security_deposit: e.target.value })} className="input-field" />
        <input type="number" placeholder="Delivery Charge" value={form.delivery_charge} onChange={(e) => setForm({ ...form, delivery_charge: e.target.value })} className="input-field" />
        <input type="number" placeholder="Total Quantity" value={form.total_quantity} onChange={(e) => setForm({ ...form, total_quantity: e.target.value })} className="input-field" />
        <input required placeholder="City" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className="input-field" />
        <input required placeholder="State" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} className="input-field" />
        <input required placeholder="Pincode" value={form.pincode} onChange={(e) => setForm({ ...form, pincode: e.target.value })} className="input-field" />
        <textarea required rows={2} placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field sm:col-span-3" />
        <div className="sm:col-span-3">
          <p className="mb-1 text-xs font-semibold text-slate-600">Product Photos</p>
          <ImageUploader folder="products" imageUrls={form.image_urls} onChange={(urls) => setForm({ ...form, image_urls: urls })} />
        </div>
        <button type="submit" className="btn-primary sm:col-span-3">Add Rental Product</button>
      </form>

      {editing && (
        <form onSubmit={saveEdit} className="card border-brand-300 p-6 grid gap-3 sm:grid-cols-3">
          <div className="sm:col-span-3 flex items-center justify-between">
            <h3 className="text-lg font-bold">Edit Product: {editing.name}</h3>
            <button type="button" onClick={() => setEditing(null)} className="text-xs font-semibold text-slate-500">Cancel</button>
          </div>
          <input required value={editing.name} onChange={(e) => setEditing({ ...editing, name: e.target.value })} placeholder="Product Name" className="input-field" />
          <select value={editing.category_id} onChange={(e) => setEditing({ ...editing, category_id: Number(e.target.value) })} className="input-field">
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <input type="number" required value={editing.rental_price} onChange={(e) => setEditing({ ...editing, rental_price: Number(e.target.value) })} placeholder="Rental Price/Day" className="input-field" />
          <input type="number" value={editing.purchase_price ?? ''} onChange={(e) => setEditing({ ...editing, purchase_price: e.target.value })} placeholder="Purchase Price (blank if rent-only)" className="input-field" />
          <input type="number" value={editing.security_deposit} onChange={(e) => setEditing({ ...editing, security_deposit: Number(e.target.value) })} placeholder="Security Deposit" className="input-field" />
          <input type="number" value={editing.delivery_charge} onChange={(e) => setEditing({ ...editing, delivery_charge: Number(e.target.value) })} placeholder="Delivery Charge" className="input-field" />
          <input type="number" value={editing.total_quantity} onChange={(e) => setEditing({ ...editing, total_quantity: Number(e.target.value) })} placeholder="Total Quantity" className="input-field" />
          <input type="number" value={editing.min_rental_days} onChange={(e) => setEditing({ ...editing, min_rental_days: Number(e.target.value) })} placeholder="Min Days" className="input-field" />
          <input type="number" value={editing.max_rental_days} onChange={(e) => setEditing({ ...editing, max_rental_days: Number(e.target.value) })} placeholder="Max Days" className="input-field" />
          <input required value={editing.city} onChange={(e) => setEditing({ ...editing, city: e.target.value })} placeholder="City" className="input-field" />
          <input required value={editing.state} onChange={(e) => setEditing({ ...editing, state: e.target.value })} placeholder="State" className="input-field" />
          <input required value={editing.pincode} onChange={(e) => setEditing({ ...editing, pincode: e.target.value })} placeholder="Pincode" className="input-field" />
          <input value={editing.damage_policy || ''} onChange={(e) => setEditing({ ...editing, damage_policy: e.target.value })} placeholder="Damage Policy" className="input-field sm:col-span-3" />
          <textarea rows={2} value={editing.description} onChange={(e) => setEditing({ ...editing, description: e.target.value })} className="input-field sm:col-span-3" />
          <div className="sm:col-span-3 flex flex-wrap gap-4 text-sm">
            <label className="flex items-center gap-2"><input type="checkbox" checked={editing.pickup_available} onChange={(e) => setEditing({ ...editing, pickup_available: e.target.checked })} /> Pickup Available</label>
            <label className="flex items-center gap-2"><input type="checkbox" checked={editing.instant_booking} onChange={(e) => setEditing({ ...editing, instant_booking: e.target.checked })} /> Instant Booking</label>
            <label className="flex items-center gap-2"><input type="checkbox" checked={editing.is_active} onChange={(e) => setEditing({ ...editing, is_active: e.target.checked })} /> Active</label>
          </div>
          <div className="sm:col-span-3">
            <p className="mb-1 text-xs font-semibold text-slate-600">Product Photos</p>
            <ImageUploader
              folder="products"
              imageUrls={editing.image_urls ?? (editing.images || []).map((i: any) => i.image_url)}
              onChange={(urls) => setEditing({ ...editing, image_urls: urls })}
            />
          </div>
          <button type="submit" className="btn-primary sm:col-span-3">Save Product Changes</button>
        </form>
      )}

      {!createOnly && (
        <div className="card p-6 space-y-3">
          <h2 className="text-lg font-bold">My Rental Products &amp; Inventory</h2>
          {products.map((p) => (
            <div key={p.id} className="flex flex-wrap items-center justify-between gap-2 border-b pb-3 text-sm">
              <div>
                <p className="font-bold">{p.name}</p>
                <p className="text-xs text-slate-500">Rent: &#8377;{p.rental_price}/day · Deposit: &#8377;{p.security_deposit} · Delivery: &#8377;{p.delivery_charge} · Stock: {p.available_quantity}/{p.total_quantity}</p>
              </div>
              <div className="flex items-center gap-2">
                <button onClick={() => setEditing(p)} className="btn-secondary text-xs">Edit Item &amp; Cost</button>
                <button
                  onClick={async () => {
                    await api.put(`/vendor/products/${p.id}/inventory`, { total_quantity: p.total_quantity + 5 });
                    load();
                  }}
                  className="btn-secondary text-xs"
                >
                  +5 Stock
                </button>
                <button onClick={async () => { await api.delete(`/vendor/products/${p.id}`); load(); }} className="text-xs text-rose-600">Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const downloadBookingReceipt = (b: any) => {
  const lines = [
    `EVENT EASE - BOOKING DETAILS`,
    `================================`,
    `Booking Code: ${b.booking_code}`,
    `Status: ${b.status}`,
    `Customer: ${b.customer_name || ''}`,
    `Vendor: ${b.vendor_name || ''}`,
    `Event Type: ${b.event_type}`,
    `Event Date: ${b.event_date}`,
    `Location: ${b.event_location}`,
    `Guests: ${b.guest_count}`,
    `--------------------------------`,
    `Items:`,
    ...(b.items || []).map((i: any) => ` - ${i.title} x${i.quantity} (${i.rental_days}d): INR ${i.total_price}`),
    `--------------------------------`,
    `Subtotal: INR ${b.subtotal}`,
    `Delivery Charge: INR ${b.delivery_charge}`,
    `Security Deposit: INR ${b.security_deposit}`,
    `Total Amount: INR ${b.total_amount}`,
    `Notes: ${b.special_instructions || 'None'}`,
  ];
  const blob = new Blob([lines.join('\n')], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${b.booking_code}.txt`;
  a.click();
  URL.revokeObjectURL(url);
};

const VendorBookings: React.FC = () => {
  const [bookings, setBookings] = useState<any[]>([]);
  const [selected, setSelected] = useState<any | null>(null);
  const [saveMsg, setSaveMsg] = useState('');
  const load = () => api.get('/vendor/bookings').then((r) => setBookings(r.data.bookings));
  useEffect(() => { load(); }, []);

  const saveBookingDetails = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected) return;
    const res = await api.put(`/vendor/bookings/${selected.id}`, {
      event_location: selected.event_location,
      guest_count: selected.guest_count,
      subtotal: selected.subtotal,
      delivery_charge: selected.delivery_charge,
      special_instructions: selected.special_instructions,
    });
    setSelected(res.data.booking);
    setSaveMsg('Booking details saved to database.');
    load();
  };

  return (
    <div className="space-y-6">
      <div className="card overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-slate-50">
            <tr>
              <th className="p-4">Booking</th>
              <th className="p-4">Customer</th>
              <th className="p-4">Event Date</th>
              <th className="p-4">Amount</th>
              <th className="p-4">Status</th>
              <th className="p-4">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {bookings.map((b) => (
              <tr key={b.id}>
                <td className="p-4 font-bold">{b.booking_code}</td>
                <td className="p-4">{b.customer_name}</td>
                <td className="p-4">{b.event_date}</td>
                <td className="p-4 font-semibold">&#8377;{b.total_amount}</td>
                <td className="p-4"><StatusBadge status={b.status} /></td>
                <td className="p-4 space-x-2">
                  <button
                    onClick={() => { setSelected(b); setSaveMsg(''); }}
                    className="btn-secondary text-xs py-1 px-2.5"
                  >
                    Details / Save
                  </button>
                  {b.status === 'PENDING' && (
                    <>
                      <button onClick={async () => { await api.post(`/vendor/bookings/${b.id}/accept`); load(); }} className="text-xs font-semibold text-emerald-600">Accept</button>
                      <button onClick={async () => { await api.post(`/vendor/bookings/${b.id}/reject`, { reason: 'Unavailable' }); load(); }} className="text-xs font-semibold text-rose-600">Reject</button>
                    </>
                  )}
                  {b.status === 'CONFIRMED' && (
                    <button onClick={async () => { await api.post(`/vendor/bookings/${b.id}/complete`); load(); }} className="text-xs font-semibold text-blue-600">Mark Completed</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selected && (
        <form onSubmit={saveBookingDetails} className="card border-brand-300 p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-3">
              <div className="rounded-lg border border-slate-200 bg-white p-1.5">
                <QRCodeSVG
                  value={JSON.stringify({
                    code: selected.booking_code,
                    status: selected.status,
                    date: selected.event_date,
                  })}
                  size={56}
                />
              </div>
              <div>
                <h3 className="text-lg font-bold text-slate-900">Booking Details: {selected.booking_code}</h3>
                <p className="text-xs text-slate-500">Customer: {selected.customer_name} · Event: {selected.event_type} ({selected.event_date})</p>
              </div>
            </div>
            <div className="flex gap-2">
              <button type="button" onClick={() => downloadBookingReceipt(selected)} className="btn-secondary text-xs">
                Download Receipt (.txt)
              </button>
              <button type="button" onClick={() => setSelected(null)} className="text-xs font-semibold text-slate-500">Close</button>
            </div>
          </div>

          {saveMsg && <div className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{saveMsg}</div>}

          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-slate-600">Event Location</label>
              <input value={selected.event_location} onChange={(e) => setSelected({ ...selected, event_location: e.target.value })} className="input-field mt-1" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600">Guest Count</label>
              <input type="number" min={1} value={selected.guest_count} onChange={(e) => setSelected({ ...selected, guest_count: Number(e.target.value) })} className="input-field mt-1" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600">Subtotal (INR)</label>
              <input type="number" min={0} value={selected.subtotal} onChange={(e) => setSelected({ ...selected, subtotal: Number(e.target.value) })} className="input-field mt-1" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600">Delivery Charge (INR)</label>
              <input type="number" min={0} value={selected.delivery_charge} onChange={(e) => setSelected({ ...selected, delivery_charge: Number(e.target.value) })} className="input-field mt-1" />
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-600">Vendor Notes / Special Instructions</label>
              <textarea rows={2} value={selected.special_instructions || ''} onChange={(e) => setSelected({ ...selected, special_instructions: e.target.value })} className="input-field mt-1" />
            </div>
          </div>

          <div className="flex items-center justify-between border-t pt-3">
            <span className="text-sm font-bold text-slate-900">
              Total Amount: &#8377;{(Number(selected.subtotal || 0) + Number(selected.delivery_charge || 0) + Number(selected.security_deposit || 0)).toFixed(2)}
            </span>
            <button type="submit" className="btn-primary">Save Booking Details</button>
          </div>
        </form>
      )}
    </div>
  );
};

const VendorAvailability: React.FC = () => {
  const [dates, setDates] = useState<any[]>([]);
  const [date, setDate] = useState('');
  const [reason, setReason] = useState('');
  const load = () => api.get('/vendor/availability').then((r) => setDates(r.data.availabilities));
  useEffect(() => { load(); }, []);
  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          await api.post('/vendor/availability', { date, is_available: false, reason });
          setDate('');
          setReason('');
          load();
        }}
        className="card p-6 space-y-3 h-fit"
      >
        <h2 className="text-lg font-bold">Block Unavailable Date</h2>
        <input type="date" required value={date} onChange={(e) => setDate(e.target.value)} className="input-field" />
        <input placeholder="Reason (optional)" value={reason} onChange={(e) => setReason(e.target.value)} className="input-field" />
        <button type="submit" className="btn-primary">Block Date</button>
      </form>
      <div className="card p-6 space-y-2">
        <h2 className="text-lg font-bold">Blocked Dates</h2>
        {dates.map((d) => (
          <div key={d.id} className="flex justify-between border-b pb-2 text-sm">
            <span>{d.date} — {d.reason || 'Unavailable'}</span>
            <StatusBadge status={d.is_available ? 'AVAILABLE' : 'BLOCKED'} />
          </div>
        ))}
      </div>
    </div>
  );
};

const VendorReviews: React.FC = () => {
  const [reviews, setReviews] = useState<any[]>([]);
  const [replies, setReplies] = useState<Record<number, string>>({});
  const load = () => api.get('/vendor/reviews').then((r) => setReviews(r.data.reviews));
  useEffect(() => { load(); }, []);
  return (
    <div className="card p-6 space-y-4">
      <h2 className="text-lg font-bold">Customer Reviews</h2>
      {reviews.map((r) => (
        <div key={r.id} className="border-b pb-4 text-sm space-y-2">
          <div className="flex justify-between"><strong>{r.customer_name}</strong><span>{r.rating} ★</span></div>
          <p>{r.comment}</p>
          {r.vendor_reply ? (
            <p className="rounded bg-slate-50 p-2 text-xs"><strong>Your Reply:</strong> {r.vendor_reply}</p>
          ) : (
            <div className="flex gap-2">
              <input placeholder="Reply to review..." value={replies[r.id] || ''} onChange={(e) => setReplies({ ...replies, [r.id]: e.target.value })} className="input-field" />
              <button onClick={async () => { await api.post(`/vendor/reviews/${r.id}/reply`, { reply: replies[r.id] }); load(); }} className="btn-secondary text-xs">Reply</button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

const VendorRevenue: React.FC = () => {
  const [rev, setRev] = useState<any>(null);
  useEffect(() => { api.get('/vendor/revenue').then((r) => setRev(r.data)); }, []);
  if (!rev) return <div>Loading revenue...</div>;
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <div className="card p-6"><p className="text-xs text-slate-500">Completed Revenue</p><p className="mt-1 text-3xl font-extrabold">&#8377;{rev.completed_revenue}</p></div>
      <div className="card p-6"><p className="text-xs text-slate-500">Confirmed Upcoming Revenue</p><p className="mt-1 text-3xl font-extrabold">&#8377;{rev.upcoming_revenue}</p></div>
    </div>
  );
};

const VendorProfileEditor: React.FC = () => {
  const [vendor, setVendor] = useState<any>(null);
  const [msg, setMsg] = useState('');
  useEffect(() => { api.get('/vendor/profile').then((r) => setVendor(r.data.vendor)); }, []);
  if (!vendor) return <div>Loading...</div>;
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        await api.put('/vendor/profile', vendor);
        setMsg('Business profile updated.');
      }}
      className="card max-w-2xl p-6 space-y-3"
    >
      <h2 className="text-lg font-bold">Business Profile</h2>
      {msg && <div className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{msg}</div>}
      <input value={vendor.business_name} onChange={(e) => setVendor({ ...vendor, business_name: e.target.value })} className="input-field" />
      <input value={vendor.service_locations} onChange={(e) => setVendor({ ...vendor, service_locations: e.target.value })} className="input-field" />
      <textarea rows={3} value={vendor.business_description} onChange={(e) => setVendor({ ...vendor, business_description: e.target.value })} className="input-field" />
      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" checked={vendor.instant_booking_enabled} onChange={(e) => setVendor({ ...vendor, instant_booking_enabled: e.target.checked })} />
        Allow Instant Booking on eligible listings
      </label>
      <button type="submit" className="btn-primary">Save Changes</button>
    </form>
  );
};

const VendorNotifications: React.FC = () => {
  const [notifs, setNotifs] = useState<any[]>([]);
  const load = () => api.get('/vendor/notifications').then((r) => setNotifs(r.data.notifications));
  useEffect(() => { load(); }, []);
  return (
    <div className="card p-6 space-y-3">
      <div className="flex justify-between"><h2 className="text-lg font-bold">Notifications</h2><button onClick={async () => { await api.post('/vendor/notifications/read-all'); load(); }} className="btn-secondary text-xs">Mark All Read</button></div>
      {notifs.map((n) => <div key={n.id} className="border-b pb-2 text-sm"><p className="font-bold">{n.title}</p><p className="text-xs text-slate-500">{n.message}</p></div>)}
    </div>
  );
};

export const VendorDashboard: React.FC = () => (
  <DashboardShell title="Vendor Dashboard" roleLabel="Vendor" navItems={NAV_ITEMS}>
    <Routes>
      <Route index element={<VendorOverview />} />
      <Route path="profile" element={<VendorProfileEditor />} />
      <Route path="services" element={<VendorServicesManager />} />
      <Route path="services/new" element={<VendorServicesManager createOnly />} />
      <Route path="products" element={<VendorProductsManager />} />
      <Route path="products/new" element={<VendorProductsManager createOnly />} />
      <Route path="availability" element={<VendorAvailability />} />
      <Route path="bookings" element={<VendorBookings />} />
      <Route path="messages" element={<MessagesPanel />} />
      <Route path="reviews" element={<VendorReviews />} />
      <Route path="revenue" element={<VendorRevenue />} />
      <Route path="notifications" element={<VendorNotifications />} />
      <Route path="support" element={<SupportTicketsPanel />} />
    </Routes>
  </DashboardShell>
);
