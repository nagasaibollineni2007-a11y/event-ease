import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Heart, ShoppingCart } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { RentalProduct } from '../types';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

export const ProductDetailPage: React.FC = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [product, setProduct] = useState<RentalProduct | null>(null);
  const [mode, setMode] = useState<'RENTAL' | 'PURCHASE'>('RENTAL');
  const [qty, setQty] = useState(1);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [eventLocation, setEventLocation] = useState('');
  const [quote, setQuote] = useState<any>(null);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api.get(`/public/products/${id}`).then((res) => setProduct(res.data.product));
  }, [id]);

  const checkAvailability = async () => {
    setError('');
    try {
      const res = await api.post(`/public/products/${id}/check-availability`, {
        mode,
        quantity: qty,
        start_date: startDate,
        end_date: endDate,
      });
      setQuote(res.data);
      if (!res.data.available && res.data.error) {
        setError(res.data.error);
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not check availability.');
    }
  };

  const handleOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return navigate('/login');
    setError('');
    setFeedback('');
    try {
      const res = await api.post('/customer/bookings', {
        vendor_id: product?.vendor_id,
        event_type: 'Equipment Order',
        event_date: startDate || new Date().toISOString().slice(0, 10),
        rental_start_date: mode === 'RENTAL' ? startDate : undefined,
        rental_end_date: mode === 'RENTAL' ? endDate : undefined,
        event_location: eventLocation,
        booking_method: product?.instant_booking ? 'INSTANT' : 'REQUEST',
        items: [{ item_type: mode, product_id: product?.id, quantity: qty }],
      });
      setFeedback(`Order ${res.data.booking.booking_code} (${res.data.booking.status}) placed!`);
      api.get(`/public/products/${id}`).then((r) => setProduct(r.data.product));
    } catch (err: any) {
      setError(err.response?.data?.error || 'Order failed.');
    }
  };

  const handleAddToCart = async () => {
    if (!user) return navigate('/login');
    try {
      await api.post('/customer/cart', {
        item_type: mode,
        product_id: product?.id,
        quantity: qty,
        rental_start_date: startDate || undefined,
        rental_end_date: endDate || undefined,
      });
      setFeedback('Added to Cart.');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not add to cart.');
    }
  };

  if (!product) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="py-20 text-center text-slate-500">Loading product...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        <div className="grid gap-8 lg:grid-cols-2">
          <div className="card overflow-hidden">
            <div className="h-80 bg-slate-200">
              {product.images?.[0] ? (
                <img src={product.images[0].image_url} alt={product.name} className="h-full w-full object-cover" />
              ) : (
                <div className="flex h-full items-center justify-center text-slate-400">No Image</div>
              )}
            </div>
            <div className="p-6 space-y-3">
              <span className="text-xs font-bold text-brand-600">{product.category_name}</span>
              <h1 className="text-2xl font-extrabold text-slate-900">{product.name}</h1>
              <p className="text-sm text-slate-600">{product.description}</p>
              <div className="grid grid-cols-2 gap-3 rounded-xl bg-slate-50 p-4 text-xs">
                <div><span className="text-slate-500">Available Stock:</span> <strong className="text-slate-900">{product.available_quantity}</strong></div>
                <div><span className="text-slate-500">Security Deposit:</span> <strong className="text-slate-900">&#8377;{product.security_deposit}/unit</strong></div>
                <div><span className="text-slate-500">Delivery Charge:</span> <strong className="text-slate-900">&#8377;{product.delivery_charge}</strong></div>
                <div><span className="text-slate-500">Min/Max Rental:</span> <strong className="text-slate-900">{product.min_rental_days}–{product.max_rental_days} days</strong></div>
              </div>
              {product.damage_policy && (
                <p className="text-xs text-slate-500"><strong>Damage Policy:</strong> {product.damage_policy}</p>
              )}
            </div>
          </div>

          <div className="card p-6 h-fit">
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setMode('RENTAL')}
                className={`flex-1 rounded-xl py-2.5 text-sm font-bold border ${mode === 'RENTAL' ? 'border-brand-600 bg-brand-50 text-brand-700' : 'border-slate-200 text-slate-600'}`}
              >
                Rent (&#8377;{product.rental_price}/day)
              </button>
              {product.purchase_price !== null && (
                <button
                  type="button"
                  onClick={() => setMode('PURCHASE')}
                  className={`flex-1 rounded-xl py-2.5 text-sm font-bold border ${mode === 'PURCHASE' ? 'border-brand-600 bg-brand-50 text-brand-700' : 'border-slate-200 text-slate-600'}`}
                >
                  Buy (&#8377;{product.purchase_price})
                </button>
              )}
            </div>

            {error && <div className="mt-4 rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}
            {feedback && <div className="mt-4 rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{feedback}</div>}

            <form onSubmit={handleOrder} className="mt-5 space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700">Quantity (Max {product.available_quantity})</label>
                <input type="number" min={1} max={product.available_quantity || 1} value={qty} onChange={(e) => setQty(Number(e.target.value))} className="input-field mt-1" />
              </div>

              {mode === 'RENTAL' && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700">Start Date</label>
                    <input type="date" required value={startDate} onChange={(e) => setStartDate(e.target.value)} className="input-field mt-1" />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700">End Date</label>
                    <input type="date" required value={endDate} onChange={(e) => setEndDate(e.target.value)} className="input-field mt-1" />
                  </div>
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-slate-700">Delivery / Event Location</label>
                <input required value={eventLocation} onChange={(e) => setEventLocation(e.target.value)} placeholder="Full address or venue" className="input-field mt-1" />
              </div>

              <button type="button" onClick={checkAvailability} className="btn-secondary w-full">
                Check Availability &amp; Calculate Cost
              </button>

              {quote?.available && (
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs space-y-1">
                  <div className="flex justify-between"><span>Subtotal ({quote.days} day{quote.days > 1 ? 's' : ''}):</span><strong>&#8377;{quote.subtotal}</strong></div>
                  <div className="flex justify-between"><span>Security Deposit:</span><strong>&#8377;{quote.security_deposit}</strong></div>
                  <div className="flex justify-between"><span>Delivery Charge:</span><strong>&#8377;{quote.delivery_charge}</strong></div>
                  <div className="flex justify-between border-t border-slate-200 pt-1.5 text-sm font-extrabold text-slate-900">
                    <span>Estimated Total:</span><span>&#8377;{quote.estimated_total}</span>
                  </div>
                </div>
              )}

              <button type="submit" className="btn-primary w-full">
                {mode === 'RENTAL' ? 'Place Rental Order' : 'Place Purchase Order'}
              </button>
              <div className="grid grid-cols-2 gap-2">
                <button type="button" onClick={handleAddToCart} className="btn-secondary text-xs">
                  <ShoppingCart className="h-3.5 w-3.5" /> Add to Cart
                </button>
                <button
                  type="button"
                  onClick={async () => {
                    if (!user) return navigate('/login');
                    await api.post('/customer/wishlist', { item_type: 'PRODUCT', product_id: product.id });
                    setFeedback('Saved to Wishlist.');
                  }}
                  className="btn-secondary text-xs"
                >
                  <Heart className="h-3.5 w-3.5" /> Save
                </button>
              </div>
            </form>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
};
