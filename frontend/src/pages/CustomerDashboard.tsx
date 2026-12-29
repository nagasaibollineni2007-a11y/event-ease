import React, { useEffect, useState } from 'react';
import { Link, Route, Routes } from 'react-router-dom';
import {
  Bell,
  Calendar,
  CreditCard,
  Heart,
  HelpCircle,
  LayoutDashboard,
  MapPin,
  MessageSquare,
  Package,
  Scale,
  Search,
  ShoppingCart,
  Star,
  User,
  Wallet,
} from 'lucide-react';
import { QRCodeSVG } from 'qrcode.react';
import api from '../services/api';
import { DashboardShell, NavItem } from '../components/DashboardShell';
import { StatusBadge } from '../components/StatusBadge';
import { MessagesPanel, SupportTicketsPanel } from '../components/SharedPanels';

const NAV_ITEMS: NavItem[] = [
  { label: 'Dashboard Overview', path: '/customer', icon: <LayoutDashboard className="h-4 w-4" /> },
  { label: 'Explore Services', path: '/services', icon: <Search className="h-4 w-4" /> },
  { label: 'Rent and Buy', path: '/rent-buy', icon: <Package className="h-4 w-4" /> },
  { label: 'My Events', path: '/customer/events', icon: <Calendar className="h-4 w-4" /> },
  { label: 'My Bookings', path: '/customer/bookings', icon: <Calendar className="h-4 w-4" /> },
  { label: 'Wishlist', path: '/customer/wishlist', icon: <Heart className="h-4 w-4" /> },
  { label: 'Cart', path: '/customer/cart', icon: <ShoppingCart className="h-4 w-4" /> },
  { label: 'Compare Vendors', path: '/compare', icon: <Scale className="h-4 w-4" /> },
  { label: 'Event & Budget Planner', path: '/customer/planner', icon: <Wallet className="h-4 w-4" /> },
  { label: 'Messages', path: '/customer/messages', icon: <MessageSquare className="h-4 w-4" /> },
  { label: 'Notifications', path: '/customer/notifications', icon: <Bell className="h-4 w-4" /> },
  { label: 'Payment History', path: '/customer/payments', icon: <CreditCard className="h-4 w-4" /> },
  { label: 'Reviews and Ratings', path: '/customer/reviews', icon: <Star className="h-4 w-4" /> },
  { label: 'My Profile', path: '/customer/profile', icon: <User className="h-4 w-4" /> },
  { label: 'Saved Addresses', path: '/customer/addresses', icon: <MapPin className="h-4 w-4" /> },
  { label: 'Help and Support', path: '/customer/support', icon: <HelpCircle className="h-4 w-4" /> },
];

const CustomerOverview: React.FC = () => {
  const [data, setData] = useState<any>(null);
  useEffect(() => {
    api.get('/customer/overview').then((res) => setData(res.data));
  }, []);
  if (!data) return <div className="text-sm text-slate-500">Loading overview...</div>;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-6">
        {[
          { label: 'Active Bookings', val: data.stats.active_bookings },
          { label: 'Pending Requests', val: data.stats.pending_requests },
          { label: 'Completed Bookings', val: data.stats.completed_bookings },
          { label: 'Wishlist Items', val: data.stats.wishlist_count },
          { label: 'Unread Notifications', val: data.stats.unread_notifications },
          { label: 'Loyalty Points', val: `${data.stats.loyalty_points ?? 0} pts` },
        ].map((s) => (
          <div key={s.label} className="card p-4">
            <p className="text-xs font-medium text-slate-500">{s.label}</p>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{s.val}</p>
          </div>
        ))}
      </div>

      <div className="card flex flex-wrap items-center justify-between gap-3 bg-gradient-to-r from-brand-50 to-amber-50 p-4 border-brand-200">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-brand-700">Rewards &amp; Referrals</p>
          <p className="text-sm font-semibold text-slate-900">
            Earn 1 Loyalty Point per &#8377;100 on completed bookings. Share your referral code: <span className="rounded bg-white px-2 py-0.5 font-mono text-brand-700 border border-brand-200">{data.stats.referral_code}</span>
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-slate-900">Upcoming Events</h2>
            <Link to="/customer/events" className="text-xs font-semibold text-brand-600">Manage</Link>
          </div>
          {data.upcoming_events.length === 0 ? (
            <p className="mt-3 text-sm text-slate-500">No upcoming events planned yet.</p>
          ) : (
            <div className="mt-3 space-y-2">
              {data.upcoming_events.map((ev: any) => (
                <div key={ev.id} className="rounded-xl bg-slate-50 p-3 text-sm flex justify-between">
                  <div>
                    <p className="font-bold">{ev.name}</p>
                    <p className="text-xs text-slate-500">{ev.event_type} · {ev.event_date}</p>
                  </div>
                  <span className="text-xs font-semibold text-brand-600">{ev.progress_percent}% Tasks</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-slate-900">Recent Bookings</h2>
            <Link to="/customer/bookings" className="text-xs font-semibold text-brand-600">View all</Link>
          </div>
          {data.recent_bookings.length === 0 ? (
            <p className="mt-3 text-sm text-slate-500">No bookings yet.</p>
          ) : (
            <div className="mt-3 space-y-2">
              {data.recent_bookings.map((b: any) => (
                <div key={b.id} className="rounded-xl bg-slate-50 p-3 text-sm flex items-center justify-between">
                  <div>
                    <p className="font-bold">{b.booking_code}</p>
                    <p className="text-xs text-slate-500">{b.vendor_name} · {b.event_date}</p>
                  </div>
                  <StatusBadge status={b.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const CustomerBookings: React.FC = () => {
  const [bookings, setBookings] = useState<any[]>([]);
  const [selected, setSelected] = useState<any | null>(null);
  const [payMsg, setPayMsg] = useState('');
  const [payErr, setPayErr] = useState('');

  const load = () => api.get('/customer/bookings').then((r) => setBookings(r.data.bookings));
  useEffect(() => { load(); }, []);

  const openDetails = async (id: number) => {
    setPayMsg('');
    setPayErr('');
    const res = await api.get(`/customer/bookings/${id}`);
    setSelected(res.data.booking);
  };

  const cancel = async (id: number) => {
    await api.post(`/customer/bookings/${id}/cancel`, { reason: 'Cancelled by customer' });
    load();
    if (selected?.id === id) openDetails(id);
  };

  const initiatePayment = async (bookingId: number, paymentType: 'ADVANCE' | 'FULL') => {
    setPayMsg('');
    setPayErr('');
    try {
      const amount = paymentType === 'ADVANCE' ? Math.round((selected.total_amount - selected.paid_amount) * 0.5) : selected.total_amount - selected.paid_amount;
      const res = await api.post('/customer/payments/create-order', { booking_id: bookingId, amount, payment_type: paymentType });
      setPayMsg(`Payment order ${res.data.razorpay_order_id} created. Complete checkout in Razorpay.`);
    } catch (err: any) {
      setPayErr(err.response?.data?.error || 'Could not initiate payment.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="card overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50">
            <tr>
              <th className="p-4">Booking ID</th>
              <th className="p-4">Vendor</th>
              <th className="p-4">Event</th>
              <th className="p-4">Total</th>
              <th className="p-4">Status</th>
              <th className="p-4">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {bookings.length === 0 ? (
              <tr><td colSpan={6} className="p-8 text-center text-slate-500">No bookings yet. Explore services or rentals to create one!</td></tr>
            ) : (
              bookings.map((b) => (
                <tr key={b.id}>
                  <td className="p-4 font-bold">{b.booking_code}</td>
                  <td className="p-4">{b.vendor_name}</td>
                  <td className="p-4">{b.event_type} ({b.event_date})</td>
                  <td className="p-4 font-semibold">&#8377;{b.total_amount}</td>
                  <td className="p-4"><StatusBadge status={b.status} /></td>
                  <td className="p-4 space-x-2">
                    <button onClick={() => openDetails(b.id)} className="btn-secondary text-xs py-1 px-2.5">
                      Details / Pay
                    </button>
                    <button
                      onClick={() => {
                        const text = [
                          `EVENT EASE - BOOKING RECEIPT`,
                          `Booking Code: ${b.booking_code}`,
                          `Vendor: ${b.vendor_name}`,
                          `Event: ${b.event_type} (${b.event_date})`,
                          `Location: ${b.event_location}`,
                          `Status: ${b.status}`,
                          `Total: INR ${b.total_amount}`,
                          `Paid: INR ${b.paid_amount}`,
                          `Notes: ${b.special_instructions || 'None'}`,
                        ].join('\n');
                        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `${b.booking_code}.txt`;
                        a.click();
                        URL.revokeObjectURL(url);
                      }}
                      className="text-xs font-semibold text-slate-700 hover:underline"
                    >
                      Save Receipt
                    </button>
                    {['PENDING', 'ACCEPTED', 'CONFIRMED'].includes(b.status) && (
                      <button onClick={() => cancel(b.id)} className="text-xs font-semibold text-rose-600 hover:underline">
                        Cancel
                      </button>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {selected && (
        <div className="card border-brand-300 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-bold text-slate-900">Booking {selected.booking_code}</h3>
              <p className="text-xs text-slate-500">{selected.vendor_name} · {selected.event_type} on {selected.event_date} · {selected.event_location}</p>
            </div>
            <button onClick={() => setSelected(null)} className="text-xs font-semibold text-slate-500">Close</button>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-xl bg-slate-50 p-4 text-xs space-y-1.5">
              <p className="font-bold text-slate-800">Items &amp; Cost Breakdown</p>
              {(selected.items || []).map((it: any) => (
                <div key={it.id} className="flex justify-between">
                  <span>{it.title} &times; {it.quantity} ({it.rental_days}d)</span>
                  <strong>&#8377;{it.total_price}</strong>
                </div>
              ))}
              <div className="border-t pt-1.5 flex justify-between"><span>Subtotal:</span><span>&#8377;{selected.subtotal}</span></div>
              <div className="flex justify-between"><span>Delivery:</span><span>&#8377;{selected.delivery_charge}</span></div>
              <div className="flex justify-between"><span>Security Deposit:</span><span>&#8377;{selected.security_deposit}</span></div>
              <div className="border-t pt-1.5 flex justify-between text-sm font-extrabold"><span>Total:</span><span>&#8377;{selected.total_amount} (Paid: &#8377;{selected.paid_amount})</span></div>
            </div>

            <div className="rounded-xl bg-slate-50 p-4 text-xs space-y-1.5">
              <p className="font-bold text-slate-800">Status Timeline &amp; QR Check-In Pass</p>
              <div className="flex flex-wrap items-center gap-4">
                <div className="rounded-lg bg-white p-2 border border-slate-200">
                  <QRCodeSVG
                    value={JSON.stringify({
                      code: selected.booking_code,
                      status: selected.status,
                      date: selected.event_date,
                      vendor: selected.vendor_name,
                    })}
                    size={84}
                  />
                </div>
                <div className="flex-1 space-y-1">
                  {(selected.history || []).map((h: any) => (
                    <div key={h.id} className="flex justify-between">
                      <span><strong>{h.to_status}</strong>{h.note ? ` — ${h.note}` : ''}</span>
                      <span className="text-slate-400">{new Date(h.created_at).toLocaleDateString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {payErr && <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-800">{payErr}</div>}
          {payMsg && <div className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{payMsg}</div>}

          {selected.total_amount > selected.paid_amount && !['CANCELLED', 'REJECTED', 'EXPIRED'].includes(selected.status) && (
            <div className="flex flex-wrap gap-2">
              <button onClick={() => initiatePayment(selected.id, 'ADVANCE')} className="btn-secondary text-xs">Pay 50% Advance</button>
              <button onClick={() => initiatePayment(selected.id, 'FULL')} className="btn-primary text-xs">Pay Full Balance (&#8377;{(selected.total_amount - selected.paid_amount).toFixed(2)})</button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

const CustomerEventsPlanner: React.FC = () => {
  const [events, setEvents] = useState<any[]>([]);
  const [form, setForm] = useState({ name: '', event_type: 'Marriage', event_date: '', location: '', guest_count: 100, total_budget: 100000 });
  const [taskInputs, setTaskInputs] = useState<Record<number, string>>({});
  const [expInputs, setExpInputs] = useState<Record<number, { title: string; amount: string }>>({});
  const [guestInputs, setGuestInputs] = useState<Record<number, { name: string; contact: string }>>({});
  const [budgetSplits, setBudgetSplits] = useState<Record<number, any[]>>({});
  const [copiedId, setCopiedId] = useState<number | null>(null);

  const load = () => api.get('/customer/events').then((r) => setEvents(r.data.events));
  useEffect(() => { load(); }, []);

  const createEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/customer/events', form);
    setForm({ name: '', event_type: 'Marriage', event_date: '', location: '', guest_count: 100, total_budget: 100000 });
    load();
  };

  return (
    <div className="space-y-6">
      <div className="card p-6">
        <h2 className="text-lg font-bold text-slate-900">Create New Event Plan</h2>
        <form onSubmit={createEvent} className="mt-4 grid gap-3 sm:grid-cols-3">
          <input required placeholder="Event Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-field" />
          <input required placeholder="Event Type" value={form.event_type} onChange={(e) => setForm({ ...form, event_type: e.target.value })} className="input-field" />
          <input type="date" required value={form.event_date} onChange={(e) => setForm({ ...form, event_date: e.target.value })} className="input-field" />
          <input required placeholder="Location" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} className="input-field" />
          <input type="number" placeholder="Guests" value={form.guest_count} onChange={(e) => setForm({ ...form, guest_count: Number(e.target.value) })} className="input-field" />
          <input type="number" placeholder="Total Budget (INR)" value={form.total_budget} onChange={(e) => setForm({ ...form, total_budget: Number(e.target.value) })} className="input-field" />
          <button type="submit" className="btn-primary sm:col-span-3">Create Event</button>
        </form>
      </div>

      {events.map((ev) => (
        <div key={ev.id} className="card p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-xl font-bold text-slate-900">{ev.name}</h3>
              <p className="text-xs text-slate-500">{ev.event_type} · {ev.event_date} · {ev.location} · {ev.guest_count} Guests</p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={async () => {
                  const res = await api.post(`/customer/events/${ev.id}/smart-plan`);
                  setBudgetSplits({ ...budgetSplits, [ev.id]: res.data.budget_recommendations });
                  load();
                }}
                className="btn-secondary text-xs"
              >
                Generate Smart Checklist &amp; Budget Split
              </button>
              <div className="text-right text-xs">
                <p className="font-bold text-slate-900">Budget: &#8377;{ev.total_budget} | Spent: &#8377;{ev.spent_amount}</p>
                <p className="text-emerald-700 font-semibold">Remaining: &#8377;{ev.remaining_budget}</p>
              </div>
            </div>
          </div>

          <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
            <div className="h-full bg-brand-600 transition-all" style={{ width: `${ev.progress_percent}%` }} />
          </div>

          {budgetSplits[ev.id] && (
            <div className="rounded-xl border border-brand-200 bg-brand-50/40 p-4 text-xs">
              <p className="font-bold text-brand-800 mb-2">Recommended Budget Allocation (Smart Template)</p>
              <div className="grid gap-2 sm:grid-cols-5">
                {budgetSplits[ev.id].map((b: any) => (
                  <div key={b.category} className="rounded-lg bg-white p-2.5 border border-brand-100">
                    <p className="font-semibold text-slate-700">{b.category}</p>
                    <p className="font-bold text-brand-700">&#8377;{b.recommended.toLocaleString()} ({b.percent}%)</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="grid gap-6 md:grid-cols-3">
            <div>
              <h4 className="text-sm font-bold text-slate-800">Checklist ({ev.completed_tasks}/{ev.total_tasks})</h4>
              <div className="mt-2 space-y-1.5">
                {ev.tasks.map((t: any) => (
                  <label key={t.id} className="flex items-center gap-2 text-sm">
                    <input
                      type="checkbox"
                      checked={t.is_completed}
                      onChange={async () => {
                        await api.post(`/customer/events/${ev.id}/tasks/${t.id}/toggle`);
                        load();
                      }}
                    />
                    <span className={t.is_completed ? 'line-through text-slate-400' : ''}>{t.title}</span>
                  </label>
                ))}
              </div>
              <div className="mt-3 flex gap-2">
                <input
                  placeholder="Add task..."
                  value={taskInputs[ev.id] || ''}
                  onChange={(e) => setTaskInputs({ ...taskInputs, [ev.id]: e.target.value })}
                  className="input-field"
                />
                <button
                  type="button"
                  onClick={async () => {
                    if (!taskInputs[ev.id]) return;
                    await api.post(`/customer/events/${ev.id}/tasks`, { title: taskInputs[ev.id] });
                    setTaskInputs({ ...taskInputs, [ev.id]: '' });
                    load();
                  }}
                  className="btn-secondary"
                >
                  Add
                </button>
              </div>
            </div>

            <div>
              <h4 className="text-sm font-bold text-slate-800">Expenses</h4>
              <div className="mt-2 space-y-1.5">
                {ev.expenses.map((ex: any) => (
                  <div key={ex.id} className="flex justify-between text-sm">
                    <span>{ex.title}</span>
                    <strong>&#8377;{ex.amount}</strong>
                  </div>
                ))}
              </div>
              <div className="mt-3 flex gap-2">
                <input
                  placeholder="Expense"
                  value={expInputs[ev.id]?.title || ''}
                  onChange={(e) => setExpInputs({ ...expInputs, [ev.id]: { ...(expInputs[ev.id] || { amount: '' }), title: e.target.value } })}
                  className="input-field"
                />
                <input
                  type="number"
                  placeholder="Amount"
                  value={expInputs[ev.id]?.amount || ''}
                  onChange={(e) => setExpInputs({ ...expInputs, [ev.id]: { ...(expInputs[ev.id] || { title: '' }), amount: e.target.value } })}
                  className="input-field w-28"
                />
                <button
                  type="button"
                  onClick={async () => {
                    const entry = expInputs[ev.id];
                    if (!entry?.title || !entry?.amount) return;
                    await api.post(`/customer/events/${ev.id}/expenses`, { title: entry.title, amount: Number(entry.amount) });
                    setExpInputs({ ...expInputs, [ev.id]: { title: '', amount: '' } });
                    load();
                  }}
                  className="btn-secondary"
                >
                  Add
                </button>
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold text-slate-800">Guests &amp; Digital Invite ({(ev.guests || []).length})</h4>
                <button
                  type="button"
                  onClick={() => {
                    const inviteText = `You are invited to ${ev.name} (${ev.event_type}) on ${ev.event_date} at ${ev.location}! Planned via EVENT EASE.`;
                    navigator.clipboard?.writeText(inviteText);
                    setCopiedId(ev.id);
                  }}
                  className="text-xs font-semibold text-brand-600 hover:underline"
                >
                  {copiedId === ev.id ? 'Copied Invite!' : 'Copy Digital Invite'}
                </button>
              </div>
              <div className="mt-2 space-y-1.5">
                {(ev.guests || []).map((g: any) => (
                  <div key={g.id} className="flex items-center justify-between text-xs border-b pb-1">
                    <span><strong>{g.name}</strong>{g.contact ? ` (${g.contact})` : ''}</span>
                    <select
                      value={g.rsvp_status}
                      onChange={async (e) => {
                        await api.patch(`/customer/events/${ev.id}/guests/${g.id}`, { rsvp_status: e.target.value });
                        load();
                      }}
                      className="rounded border px-1.5 py-0.5 text-[11px]"
                    >
                      <option value="INVITED">INVITED</option>
                      <option value="CONFIRMED">CONFIRMED</option>
                      <option value="DECLINED">DECLINED</option>
                    </select>
                  </div>
                ))}
              </div>
              <div className="mt-3 flex gap-2">
                <input
                  placeholder="Guest Name"
                  value={guestInputs[ev.id]?.name || ''}
                  onChange={(e) => setGuestInputs({ ...guestInputs, [ev.id]: { ...(guestInputs[ev.id] || { contact: '' }), name: e.target.value } })}
                  className="input-field text-xs"
                />
                <input
                  placeholder="Phone / Email"
                  value={guestInputs[ev.id]?.contact || ''}
                  onChange={(e) => setGuestInputs({ ...guestInputs, [ev.id]: { ...(guestInputs[ev.id] || { name: '' }), contact: e.target.value } })}
                  className="input-field text-xs"
                />
                <button
                  type="button"
                  onClick={async () => {
                    const entry = guestInputs[ev.id];
                    if (!entry?.name) return;
                    await api.post(`/customer/events/${ev.id}/guests`, entry);
                    setGuestInputs({ ...guestInputs, [ev.id]: { name: '', contact: '' } });
                    load();
                  }}
                  className="btn-secondary text-xs"
                >
                  Invite
                </button>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

const CustomerCart: React.FC = () => {
  const [cart, setCart] = useState<any>(null);
  const [eventDate, setEventDate] = useState('');
  const [location, setLocation] = useState('');
  const [msg, setMsg] = useState('');

  const load = () => api.get('/customer/cart').then((r) => setCart(r.data));
  useEffect(() => { load(); }, []);

  const checkout = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cart?.items?.length) return;
    // Group cart items by vendor_id
    const byVendor: Record<number, any[]> = {};
    for (const item of cart.items) {
      byVendor[item.vendor_id] = byVendor[item.vendor_id] || [];
      byVendor[item.vendor_id].push({
        item_type: item.item_type,
        service_id: item.service_id,
        package_id: item.package_id,
        product_id: item.product_id,
        quantity: item.quantity,
      });
    }
    for (const [vid, items] of Object.entries(byVendor)) {
      await api.post('/customer/bookings', {
        vendor_id: Number(vid),
        event_type: 'Other Custom Events',
        event_date: eventDate,
        event_location: location,
        booking_method: 'REQUEST',
        items,
      });
    }
    setMsg('Bookings submitted for all cart items!');
  };

  if (!cart) return <div>Loading cart...</div>;

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="card p-6 lg:col-span-2 space-y-3">
        <h2 className="text-lg font-bold">Shopping Cart</h2>
        {msg && <div className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{msg}</div>}
        {cart.items.length === 0 ? (
          <p className="text-sm text-slate-500">Your cart is empty.</p>
        ) : (
          cart.items.map((ci: any) => (
            <div key={ci.id} className="flex items-center justify-between border-b border-slate-100 pb-3 text-sm">
              <div>
                <p className="font-bold">{ci.title}</p>
                <p className="text-xs text-slate-500">{ci.item_type} · {ci.vendor_name} · Qty {ci.quantity}</p>
              </div>
              <div className="flex items-center gap-3">
                <strong>&#8377;{ci.line_total}</strong>
                <button
                  onClick={async () => { await api.delete(`/customer/cart/${ci.id}`); load(); }}
                  className="text-xs text-rose-600 hover:underline"
                >
                  Remove
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      <form onSubmit={checkout} className="card p-6 h-fit space-y-3">
        <h3 className="font-bold text-slate-900">Order Summary</h3>
        <div className="text-sm space-y-1">
          <div className="flex justify-between"><span>Subtotal</span><span>&#8377;{cart.summary.subtotal}</span></div>
          <div className="flex justify-between"><span>Delivery</span><span>&#8377;{cart.summary.delivery_charge}</span></div>
          <div className="flex justify-between"><span>Deposits</span><span>&#8377;{cart.summary.security_deposit}</span></div>
          <div className="flex justify-between border-t pt-2 font-extrabold"><span>Estimated Total</span><span>&#8377;{cart.summary.estimated_total}</span></div>
        </div>
        <input type="date" required value={eventDate} onChange={(e) => setEventDate(e.target.value)} className="input-field" />
        <input required placeholder="Event Location" value={location} onChange={(e) => setLocation(e.target.value)} className="input-field" />
        <button type="submit" className="btn-primary w-full">Proceed to Booking</button>
      </form>
    </div>
  );
};

const CustomerWishlist: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const load = () => api.get('/customer/wishlist').then((r) => setItems(r.data.items));
  useEffect(() => { load(); }, []);

  return (
    <div className="card p-6 space-y-3">
      <h2 className="text-lg font-bold">Saved Wishlist</h2>
      {items.length === 0 ? (
        <p className="text-sm text-slate-500">No saved items yet.</p>
      ) : (
        items.map((wi) => {
          const obj = wi.service || wi.product;
          return (
            <div key={wi.id} className="flex items-center justify-between border-b border-slate-100 pb-3 text-sm">
              <div>
                <p className="font-bold">{obj?.name}</p>
                <p className="text-xs text-slate-500">{wi.item_type}</p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={async () => { await api.post(`/customer/wishlist/${wi.id}/move-to-cart`); load(); }}
                  className="btn-secondary text-xs"
                >
                  Move to Cart
                </button>
                <button
                  onClick={async () => { await api.delete(`/customer/wishlist/${wi.id}`); load(); }}
                  className="text-xs text-rose-600"
                >
                  Remove
                </button>
              </div>
            </div>
          );
        })
      )}
    </div>
  );
};

const CustomerPayments: React.FC = () => {
  const [data, setData] = useState<any>(null);
  useEffect(() => { api.get('/customer/payments').then((r) => setData(r.data)); }, []);
  if (!data) return <div>Loading payments...</div>;
  return (
    <div className="space-y-4">
      {!data.gateway?.configured && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          <strong>Payment Gateway Setup Notice:</strong> {data.gateway?.message}
        </div>
      )}
      <div className="card p-6">
        <h2 className="text-lg font-bold">Payment History</h2>
        {data.payments.length === 0 ? (
          <p className="mt-2 text-sm text-slate-500">No payments recorded yet.</p>
        ) : (
          <div className="mt-4 space-y-2">
            {data.payments.map((p: any) => (
              <div key={p.id} className="flex items-center justify-between border-b pb-2 text-sm">
                <div>
                  <p className="font-bold">{p.transaction_id}</p>
                  <p className="text-xs text-slate-500">Booking {p.booking_code} · {p.payment_type}</p>
                </div>
                <div className="flex items-center gap-3">
                  <strong>&#8377;{p.amount}</strong>
                  <StatusBadge status={p.status} />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

const CustomerReviews: React.FC = () => {
  const [reviews, setReviews] = useState<any[]>([]);
  const [bookings, setBookings] = useState<any[]>([]);
  const [bookingId, setBookingId] = useState('');
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [error, setError] = useState('');

  const load = () => {
    api.get('/customer/reviews').then((r) => setReviews(r.data.reviews));
    api.get('/customer/bookings?status=COMPLETED').then((r) => setBookings(r.data.bookings));
  };
  useEffect(() => { load(); }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      await api.post('/customer/reviews', { booking_id: Number(bookingId), rating, comment });
      setComment('');
      load();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not submit review.');
    }
  };

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <form onSubmit={submit} className="card p-6 space-y-3 h-fit">
        <h2 className="text-lg font-bold">Write a Review (Completed Bookings)</h2>
        {error && <div className="rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}
        <select required value={bookingId} onChange={(e) => setBookingId(e.target.value)} className="input-field">
          <option value="">Select Completed Booking</option>
          {bookings.map((b) => <option key={b.id} value={b.id}>{b.booking_code} — {b.vendor_name}</option>)}
        </select>
        <select value={rating} onChange={(e) => setRating(Number(e.target.value))} className="input-field">
          {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n} Stars</option>)}
        </select>
        <textarea required rows={3} placeholder="Share your experience..." value={comment} onChange={(e) => setComment(e.target.value)} className="input-field" />
        <button type="submit" className="btn-primary">Submit Review</button>
      </form>

      <div className="card p-6 space-y-3">
        <h2 className="text-lg font-bold">My Reviews</h2>
        {reviews.length === 0 ? (
          <p className="text-sm text-slate-500">No reviews submitted yet.</p>
        ) : (
          reviews.map((r) => (
            <div key={r.id} className="border-b pb-3 text-sm">
              <div className="flex justify-between">
                <strong>{r.vendor_name}</strong>
                <span>{r.rating} ★</span>
              </div>
              <p className="mt-1 text-slate-600">{r.comment}</p>
              <button
                onClick={async () => {
                  await api.post(`/customer/reviews/${r.id}/report`, { reason: 'Flagged for moderation' });
                  load();
                }}
                className="mt-1 text-[11px] font-semibold text-slate-400 hover:text-rose-600"
              >
                {r.is_reported ? 'Reported' : 'Report Review'}
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

const CustomerProfileAndAddresses: React.FC<{ mode: 'profile' | 'addresses' }> = ({ mode }) => {
  const [profile, setProfile] = useState<any>({ full_name: '', city: '', state: '', pincode: '' });
  const [addresses, setAddresses] = useState<any[]>([]);
  const [addrForm, setAddrForm] = useState({ label: 'Home', recipient_name: '', mobile: '', address_line: '', city: '', state: '', pincode: '' });
  const [msg, setMsg] = useState('');

  const load = () => {
    api.get('/customer/profile').then((r) => r.data.profile && setProfile(r.data.profile));
    api.get('/customer/addresses').then((r) => setAddresses(r.data.addresses));
  };
  useEffect(() => { load(); }, []);

  const [pwdForm, setPwdForm] = useState({ current_password: '', new_password: '', confirm_password: '' });
  const [pwdMsg, setPwdMsg] = useState('');
  const [pwdErr, setPwdErr] = useState('');

  if (mode === 'profile') {
    return (
      <div className="grid gap-6 lg:grid-cols-2">
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            await api.put('/customer/profile', profile);
            setMsg('Profile updated.');
          }}
          className="card p-6 space-y-3"
        >
          <h2 className="text-lg font-bold">My Profile</h2>
          {msg && <div className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{msg}</div>}
          <input placeholder="Full Name" value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} className="input-field" />
          <input placeholder="City" value={profile.city} onChange={(e) => setProfile({ ...profile, city: e.target.value })} className="input-field" />
          <input placeholder="State" value={profile.state} onChange={(e) => setProfile({ ...profile, state: e.target.value })} className="input-field" />
          <input placeholder="Pincode" value={profile.pincode} onChange={(e) => setProfile({ ...profile, pincode: e.target.value })} className="input-field" />
          <button type="submit" className="btn-primary">Save Profile</button>
        </form>

        <form
          onSubmit={async (e) => {
            e.preventDefault();
            setPwdMsg('');
            setPwdErr('');
            try {
              await api.post('/auth/change-password', pwdForm);
              setPwdMsg('Password changed successfully.');
              setPwdForm({ current_password: '', new_password: '', confirm_password: '' });
            } catch (err: any) {
              setPwdErr(err.response?.data?.error || 'Could not change password.');
            }
          }}
          className="card p-6 space-y-3 h-fit"
        >
          <h2 className="text-lg font-bold">Change Password</h2>
          {pwdErr && <div className="rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{pwdErr}</div>}
          {pwdMsg && <div className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{pwdMsg}</div>}
          <input type="password" required placeholder="Current Password" value={pwdForm.current_password} onChange={(e) => setPwdForm({ ...pwdForm, current_password: e.target.value })} className="input-field" />
          <input type="password" required placeholder="New Password" value={pwdForm.new_password} onChange={(e) => setPwdForm({ ...pwdForm, new_password: e.target.value })} className="input-field" />
          <input type="password" required placeholder="Confirm New Password" value={pwdForm.confirm_password} onChange={(e) => setPwdForm({ ...pwdForm, confirm_password: e.target.value })} className="input-field" />
          <button type="submit" className="btn-secondary">Update Password</button>
        </form>
      </div>
    );
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          await api.post('/customer/addresses', addrForm);
          setAddrForm({ label: 'Home', recipient_name: '', mobile: '', address_line: '', city: '', state: '', pincode: '' });
          load();
        }}
        className="card p-6 space-y-3"
      >
        <h2 className="text-lg font-bold">Add Address</h2>
        <input placeholder="Label (Home/Venue)" value={addrForm.label} onChange={(e) => setAddrForm({ ...addrForm, label: e.target.value })} className="input-field" />
        <input required placeholder="Recipient Name" value={addrForm.recipient_name} onChange={(e) => setAddrForm({ ...addrForm, recipient_name: e.target.value })} className="input-field" />
        <input required placeholder="Mobile" value={addrForm.mobile} onChange={(e) => setAddrForm({ ...addrForm, mobile: e.target.value })} className="input-field" />
        <input required placeholder="Address Line" value={addrForm.address_line} onChange={(e) => setAddrForm({ ...addrForm, address_line: e.target.value })} className="input-field" />
        <div className="grid grid-cols-3 gap-2">
          <input required placeholder="City" value={addrForm.city} onChange={(e) => setAddrForm({ ...addrForm, city: e.target.value })} className="input-field" />
          <input required placeholder="State" value={addrForm.state} onChange={(e) => setAddrForm({ ...addrForm, state: e.target.value })} className="input-field" />
          <input required placeholder="Pincode" value={addrForm.pincode} onChange={(e) => setAddrForm({ ...addrForm, pincode: e.target.value })} className="input-field" />
        </div>
        <button type="submit" className="btn-primary">Save Address</button>
      </form>
      <div className="card p-6 space-y-3">
        <h2 className="text-lg font-bold">Saved Addresses</h2>
        {addresses.map((a) => (
          <div key={a.id} className="flex justify-between border-b pb-2 text-sm">
            <div>
              <p className="font-bold">{a.label} — {a.recipient_name}</p>
              <p className="text-xs text-slate-500">{a.address_line}, {a.city}, {a.state} {a.pincode}</p>
            </div>
            <button onClick={async () => { await api.delete(`/customer/addresses/${a.id}`); load(); }} className="text-xs text-rose-600">Delete</button>
          </div>
        ))}
      </div>
    </div>
  );
};

const CustomerNotifications: React.FC = () => {
  const [notifs, setNotifs] = useState<any[]>([]);
  const load = () => api.get('/customer/notifications').then((r) => setNotifs(r.data.notifications));
  useEffect(() => { load(); }, []);
  return (
    <div className="card p-6 space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold">Notifications</h2>
        <button onClick={async () => { await api.post('/customer/notifications/read-all'); load(); }} className="btn-secondary text-xs">Mark All Read</button>
      </div>
      {notifs.map((n) => (
        <div key={n.id} className={`rounded-xl border p-3 text-sm ${n.is_read ? 'bg-white' : 'bg-brand-50/40 border-brand-200'}`}>
          <p className="font-bold">{n.title}</p>
          <p className="text-xs text-slate-600">{n.message}</p>
        </div>
      ))}
    </div>
  );
};

export const CustomerDashboard: React.FC = () => (
  <DashboardShell title="Customer Dashboard" roleLabel="Customer" navItems={NAV_ITEMS}>
    <Routes>
      <Route index element={<CustomerOverview />} />
      <Route path="events" element={<CustomerEventsPlanner />} />
      <Route path="planner" element={<CustomerEventsPlanner />} />
      <Route path="bookings" element={<CustomerBookings />} />
      <Route path="wishlist" element={<CustomerWishlist />} />
      <Route path="cart" element={<CustomerCart />} />
      <Route path="messages" element={<MessagesPanel />} />
      <Route path="notifications" element={<CustomerNotifications />} />
      <Route path="payments" element={<CustomerPayments />} />
      <Route path="reviews" element={<CustomerReviews />} />
      <Route path="profile" element={<CustomerProfileAndAddresses mode="profile" />} />
      <Route path="addresses" element={<CustomerProfileAndAddresses mode="addresses" />} />
      <Route path="support" element={<SupportTicketsPanel />} />
    </Routes>
  </DashboardShell>
);
