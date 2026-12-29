import React, { useEffect, useState } from 'react';
import { Route, Routes } from 'react-router-dom';
import {
  Activity,
  Briefcase,
  Calendar,
  CreditCard,
  FolderKanban,
  LayoutDashboard,
  MessageSquareWarning,
  Package,
  ShieldCheck,
  Star,
  Users,
} from 'lucide-react';
import api from '../services/api';
import { DashboardShell, NavItem } from '../components/DashboardShell';
import { StatusBadge } from '../components/StatusBadge';

const NAV_ITEMS: NavItem[] = [
  { label: 'Dashboard Overview', path: '/admin', icon: <LayoutDashboard className="h-4 w-4" /> },
  { label: 'Manage Customers', path: '/admin/customers', icon: <Users className="h-4 w-4" /> },
  { label: 'Manage Vendors', path: '/admin/vendors', icon: <Briefcase className="h-4 w-4" /> },
  { label: 'Vendor Verification', path: '/admin/verification', icon: <ShieldCheck className="h-4 w-4" /> },
  { label: 'Manage Services', path: '/admin/services', icon: <Briefcase className="h-4 w-4" /> },
  { label: 'Manage Rental Products', path: '/admin/products', icon: <Package className="h-4 w-4" /> },
  { label: 'Manage Categories', path: '/admin/categories', icon: <FolderKanban className="h-4 w-4" /> },
  { label: 'Manage Bookings', path: '/admin/bookings', icon: <Calendar className="h-4 w-4" /> },
  { label: 'Manage Transactions', path: '/admin/transactions', icon: <CreditCard className="h-4 w-4" /> },
  { label: 'Manage Complaints', path: '/admin/tickets', icon: <MessageSquareWarning className="h-4 w-4" /> },
  { label: 'Manage Reviews', path: '/admin/reviews', icon: <Star className="h-4 w-4" /> },
  { label: 'Admin Activity Logs', path: '/admin/logs', icon: <Activity className="h-4 w-4" /> },
];

const AdminOverview: React.FC = () => {
  const [data, setData] = useState<any>(null);
  useEffect(() => { api.get('/admin/overview').then((r) => setData(r.data)); }, []);
  if (!data) return <div className="text-sm text-slate-500">Loading platform analytics...</div>;
  const s = data.stats;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {[
          { label: 'Customers', val: s.total_customers },
          { label: 'Total Vendors', val: s.total_vendors },
          { label: 'Pending Approvals', val: s.pending_vendors },
          { label: 'Total Bookings', val: s.total_bookings },
          { label: 'Completed GMV', val: `₹${s.platform_gmv}` },
        ].map((item) => (
          <div key={item.label} className="card p-4">
            <p className="text-xs text-slate-500">{item.label}</p>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{item.val}</p>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <h2 className="font-bold text-slate-900">Recent Admin Activity Logs</h2>
        <div className="mt-3 space-y-2 text-sm">
          {data.recent_logs.map((l: any) => (
            <div key={l.id} className="flex justify-between border-b pb-2">
              <span><strong>{l.action}</strong> on {l.target_type} #{l.target_id}</span>
              <span className="text-xs text-slate-400">{new Date(l.created_at).toLocaleString()}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const AdminVendors: React.FC<{ pendingOnly?: boolean }> = ({ pendingOnly }) => {
  const [vendors, setVendors] = useState<any[]>([]);
  const load = () => {
    const url = pendingOnly ? '/admin/vendors?status=PENDING_APPROVAL' : '/admin/vendors';
    api.get(url).then((r) => setVendors(r.data.vendors));
  };
  useEffect(() => { load(); }, [pendingOnly]);

  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b bg-slate-50">
          <tr>
            <th className="p-4">Business</th>
            <th className="p-4">Owner &amp; Email</th>
            <th className="p-4">Location</th>
            <th className="p-4">Status</th>
            <th className="p-4">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y">
          {vendors.map((v) => (
            <tr key={v.id}>
              <td className="p-4 font-bold">{v.business_name}</td>
              <td className="p-4">{v.owner_name} ({v.email})</td>
              <td className="p-4">{v.city}, {v.state}</td>
              <td className="p-4"><StatusBadge status={v.status} /></td>
              <td className="p-4 space-x-2">
                {v.status !== 'APPROVED' && (
                  <button onClick={async () => { await api.post(`/admin/vendors/${v.id}/approve`); load(); }} className="text-xs font-semibold text-emerald-600">Approve</button>
                )}
                {v.status === 'PENDING_APPROVAL' && (
                  <button onClick={async () => { await api.post(`/admin/vendors/${v.id}/reject`, { reason: 'Incomplete documentation' }); load(); }} className="text-xs font-semibold text-rose-600">Reject</button>
                )}
                {v.status === 'APPROVED' && (
                  <button onClick={async () => { await api.post(`/admin/vendors/${v.id}/suspend`, { reason: 'Policy review' }); load(); }} className="text-xs font-semibold text-amber-600">Suspend</button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const AdminCustomers: React.FC = () => {
  const [customers, setCustomers] = useState<any[]>([]);
  const load = () => api.get('/admin/customers').then((r) => setCustomers(r.data.customers));
  useEffect(() => { load(); }, []);
  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b bg-slate-50">
          <tr><th className="p-4">Name</th><th className="p-4">Email</th><th className="p-4">City</th><th className="p-4">Status</th><th className="p-4">Action</th></tr>
        </thead>
        <tbody className="divide-y">
          {customers.map((c) => (
            <tr key={c.id}>
              <td className="p-4 font-bold">{c.profile?.full_name || 'Customer'}</td>
              <td className="p-4">{c.email}</td>
              <td className="p-4">{c.profile?.city}</td>
              <td className="p-4"><StatusBadge status={c.is_suspended ? 'SUSPENDED' : 'ACTIVE'} /></td>
              <td className="p-4">
                <button onClick={async () => { await api.post(`/admin/customers/${c.id}/toggle-status`); load(); }} className="text-xs font-semibold text-brand-600">
                  {c.is_suspended ? 'Reactivate' : 'Suspend'}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const AdminCategories: React.FC = () => {
  const [svcCats, setSvcCats] = useState<any[]>([]);
  const [rentCats, setRentCats] = useState<any[]>([]);
  const [newSvc, setNewSvc] = useState('');
  const [newRent, setNewRent] = useState('');

  const load = () => {
    api.get('/admin/categories/services').then((r) => setSvcCats(r.data.categories));
    api.get('/admin/categories/rentals').then((r) => setRentCats(r.data.categories));
  };
  useEffect(() => { load(); }, []);

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="card p-6 space-y-3">
        <h2 className="font-bold">Service Categories ({svcCats.length})</h2>
        <div className="flex gap-2">
          <input placeholder="New service category" value={newSvc} onChange={(e) => setNewSvc(e.target.value)} className="input-field" />
          <button onClick={async () => { if (!newSvc) return; await api.post('/admin/categories/services', { name: newSvc }); setNewSvc(''); load(); }} className="btn-primary">Add</button>
        </div>
        <div className="flex flex-wrap gap-2">{svcCats.map((c) => <span key={c.id} className="rounded-full bg-slate-100 px-3 py-1 text-xs">{c.name}</span>)}</div>
      </div>
      <div className="card p-6 space-y-3">
        <h2 className="font-bold">Rental Categories ({rentCats.length})</h2>
        <div className="flex gap-2">
          <input placeholder="New rental category" value={newRent} onChange={(e) => setNewRent(e.target.value)} className="input-field" />
          <button onClick={async () => { if (!newRent) return; await api.post('/admin/categories/rentals', { name: newRent }); setNewRent(''); load(); }} className="btn-primary">Add</button>
        </div>
        <div className="flex flex-wrap gap-2">{rentCats.map((c) => <span key={c.id} className="rounded-full bg-slate-100 px-3 py-1 text-xs">{c.name}</span>)}</div>
      </div>
    </div>
  );
};

const AdminSimpleTable: React.FC<{
  endpoint: string;
  dataKey: string;
  title: string;
  deletePrefix?: string;
  toggleReviewHide?: boolean;
}> = ({ endpoint, dataKey, title, deletePrefix, toggleReviewHide }) => {
  const [rows, setRows] = useState<any[]>([]);
  const load = () => api.get(endpoint).then((r) => setRows(r.data[dataKey]));
  useEffect(() => { load(); }, [endpoint]);
  return (
    <div className="card p-6 space-y-3">
      <h2 className="text-lg font-bold">{title} ({rows.length})</h2>
      {rows.length === 0 ? (
        <p className="text-sm text-slate-500">No records found.</p>
      ) : (
        rows.map((item) => (
          <div key={item.id} className="flex flex-wrap items-center justify-between gap-2 border-b pb-2.5 text-sm">
            <div>
              <p className="font-bold">
                {item.name || item.booking_code || item.transaction_id || item.ticket_code || item.action || item.comment}
              </p>
              <p className="text-xs text-slate-500">
                {item.vendor_name || item.user_email || item.admin_email || item.category_name || ''}
                {item.total_amount !== undefined ? ` · ₹${item.total_amount}` : ''}
                {item.starting_price !== undefined ? ` · ₹${item.starting_price}` : ''}
                {item.rental_price !== undefined ? ` · ₹${item.rental_price}/day` : ''}
                {item.is_reported ? ' · REPORTED' : ''}
              </p>
            </div>
            <div className="flex items-center gap-2">
              {item.status && <StatusBadge status={item.status} />}
              {deletePrefix && (
                <button
                  onClick={async () => {
                    await api.delete(`${deletePrefix}/${item.id}`);
                    load();
                  }}
                  className="text-xs font-semibold text-rose-600 hover:underline"
                >
                  Remove
                </button>
              )}
              {toggleReviewHide && (
                <button
                  onClick={async () => {
                    await api.post(`/admin/reviews/${item.id}/toggle-hide`);
                    load();
                  }}
                  className="btn-secondary text-xs py-1 px-2.5"
                >
                  {item.is_hidden ? 'Unhide' : 'Hide'}
                </button>
              )}
            </div>
          </div>
        ))
      )}
    </div>
  );
};

const AdminTickets: React.FC = () => {
  const [tickets, setTickets] = useState<any[]>([]);
  const [replies, setReplies] = useState<Record<number, string>>({});
  const load = () => api.get('/admin/tickets').then((r) => setTickets(r.data.tickets));
  useEffect(() => { load(); }, []);

  return (
    <div className="card p-6 space-y-4">
      <h2 className="text-lg font-bold">Support Tickets &amp; Complaints</h2>
      {tickets.map((t) => (
        <div key={t.id} className="rounded-xl border p-4 space-y-2 text-sm">
          <div className="flex justify-between">
            <strong>{t.ticket_code} — {t.subject}</strong>
            <StatusBadge status={t.status} />
          </div>
          <p className="text-xs text-slate-600">{t.user_email}: {t.description}</p>
          <div className="flex gap-2">
            <input placeholder="Admin reply..." value={replies[t.id] || ''} onChange={(e) => setReplies({ ...replies, [t.id]: e.target.value })} className="input-field" />
            <button onClick={async () => { await api.post(`/admin/tickets/${t.id}/update`, { status: 'RESOLVED', reply: replies[t.id] }); load(); }} className="btn-primary text-xs">Resolve</button>
          </div>
        </div>
      ))}
    </div>
  );
};

export const AdminDashboard: React.FC = () => (
  <DashboardShell title="Admin Control Center" roleLabel="Admin" navItems={NAV_ITEMS}>
    <Routes>
      <Route index element={<AdminOverview />} />
      <Route path="customers" element={<AdminCustomers />} />
      <Route path="vendors" element={<AdminVendors />} />
      <Route path="verification" element={<AdminVendors pendingOnly />} />
      <Route path="services" element={<AdminSimpleTable endpoint="/admin/services" dataKey="services" title="All Services" deletePrefix="/admin/services" />} />
      <Route path="products" element={<AdminSimpleTable endpoint="/admin/products" dataKey="products" title="All Rental Products" deletePrefix="/admin/products" />} />
      <Route path="categories" element={<AdminCategories />} />
      <Route path="bookings" element={<AdminSimpleTable endpoint="/admin/bookings" dataKey="bookings" title="Platform Bookings" />} />
      <Route path="transactions" element={<AdminSimpleTable endpoint="/admin/transactions" dataKey="payments" title="Payment Transactions" />} />
      <Route path="tickets" element={<AdminTickets />} />
      <Route path="reviews" element={<AdminSimpleTable endpoint="/admin/reviews" dataKey="reviews" title="Customer Reviews" toggleReviewHide />} />
      <Route path="logs" element={<AdminSimpleTable endpoint="/admin/logs" dataKey="logs" title="Admin Activity Logs" />} />
    </Routes>
  </DashboardShell>
);
