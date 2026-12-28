import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Heart, MapPin, ShieldCheck, ShoppingCart, Star } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { Service } from '../types';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

export const ServiceDetailPage: React.FC = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [service, setService] = useState<Service | null>(null);
  const [reviews, setReviews] = useState<any[]>([]);
  const [selectedPkgId, setSelectedPkgId] = useState<number | null>(null);
  const [eventType, setEventType] = useState('Marriage');
  const [eventDate, setEventDate] = useState('');
  const [eventLocation, setEventLocation] = useState('');
  const [guestCount, setGuestCount] = useState(100);
  const [instructions, setInstructions] = useState('');
  const [bookingMethod, setBookingMethod] = useState<'INSTANT' | 'REQUEST'>('REQUEST');
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api.get(`/public/services/${id}`).then((res) => {
      setService(res.data.service);
      setReviews(res.data.reviews || []);
      if (res.data.service.instant_booking) setBookingMethod('INSTANT');
    });
  }, [id]);

  const handleBook = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) {
      navigate('/login');
      return;
    }
    setError('');
    setFeedback('');
    try {
      const res = await api.post('/customer/bookings', {
        vendor_id: service?.vendor_id,
        event_type: eventType,
        event_date: eventDate,
        event_location: eventLocation,
        guest_count: guestCount,
        special_instructions: instructions,
        booking_method: bookingMethod,
        items: [
          {
            item_type: 'SERVICE',
            service_id: service?.id,
            package_id: selectedPkgId,
            quantity: 1,
          },
        ],
      });
      setFeedback(`Booking ${res.data.booking.booking_code} (${res.data.booking.status}) created!`);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Booking failed.');
    }
  };

  const handleAddToCart = async () => {
    if (!user) return navigate('/login');
    await api.post('/customer/cart', { item_type: 'SERVICE', service_id: service?.id, package_id: selectedPkgId, quantity: 1 });
    setFeedback('Added to Cart.');
  };

  const handleWishlist = async () => {
    if (!user) return navigate('/login');
    await api.post('/customer/wishlist', { item_type: 'SERVICE', service_id: service?.id });
    setFeedback('Saved to Wishlist.');
  };

  if (!service) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="py-20 text-center text-slate-500">Loading service details...</div>
      </div>
    );
  }

  const activePkg = service.packages?.find((p) => p.id === selectedPkgId);
  const displayPrice = activePkg ? activePkg.price : service.starting_price;

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6">
        <div className="grid gap-8 lg:grid-cols-3">
          <div className="lg:col-span-2 space-y-6">
            <div className="card overflow-hidden">
              <div className="h-72 sm:h-96 bg-slate-200">
                {service.images?.[0] ? (
                  <img src={service.images[0].image_url} alt={service.name} className="h-full w-full object-cover" />
                ) : (
                  <div className="flex h-full items-center justify-center text-slate-400">No Image</div>
                )}
              </div>
              <div className="p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="rounded-full bg-brand-50 px-3 py-1 text-xs font-semibold text-brand-700">
                    {service.category_name}
                  </span>
                  <div className="flex items-center gap-3 text-sm">
                    <span className="inline-flex items-center gap-1 font-semibold">
                      <Star className="h-4 w-4 fill-amber-400 text-amber-400" /> {service.avg_rating.toFixed(1)} ({service.total_reviews})
                    </span>
                    {service.vendor_verified && (
                      <span className="inline-flex items-center gap-1 font-semibold text-emerald-700">
                        <ShieldCheck className="h-4 w-4" /> Verified Vendor
                      </span>
                    )}
                  </div>
                </div>
                <h1 className="mt-3 text-2xl font-extrabold text-slate-900 sm:text-3xl">{service.name}</h1>
                <p className="mt-1 text-sm font-medium text-slate-500">
                  Provided by <span className="text-slate-900">{service.vendor_name}</span> · <MapPin className="inline h-3.5 w-3.5" /> {service.city}, {service.state} ({service.coverage_area})
                </p>
                <p className="mt-4 text-sm text-slate-700 leading-relaxed">{service.description}</p>

                {service.terms_and_conditions && (
                  <div className="mt-5 rounded-xl bg-slate-50 p-4 text-xs text-slate-600">
                    <span className="font-semibold text-slate-800">Terms &amp; Conditions: </span>
                    {service.terms_and_conditions}
                  </div>
                )}
              </div>
            </div>

            {service.packages && service.packages.length > 0 && (
              <div className="card p-6">
                <h2 className="text-lg font-bold text-slate-900">Select a Package</h2>
                <div className="mt-4 grid gap-3 sm:grid-cols-2">
                  {service.packages.map((pkg) => (
                    <button
                      type="button"
                      key={pkg.id}
                      onClick={() => setSelectedPkgId(pkg.id === selectedPkgId ? null : pkg.id)}
                      className={`rounded-xl border p-4 text-left transition ${
                        selectedPkgId === pkg.id ? 'border-brand-600 bg-brand-50/40' : 'border-slate-200 hover:border-slate-300'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-900">{pkg.name}</span>
                        <span className="font-extrabold text-brand-600">&#8377;{pkg.price.toLocaleString()}</span>
                      </div>
                      {pkg.description && <p className="mt-1 text-xs text-slate-600">{pkg.description}</p>}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="card p-6">
              <h2 className="text-lg font-bold text-slate-900">Verified Customer Reviews ({reviews.length})</h2>
              {reviews.length === 0 ? (
                <p className="mt-2 text-sm text-slate-500">No reviews yet.</p>
              ) : (
                <div className="mt-4 space-y-4">
                  {reviews.map((r) => (
                    <div key={r.id} className="border-b border-slate-100 pb-3">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-bold text-slate-900">{r.customer_name}</span>
                        <span className="text-xs font-semibold text-amber-600">{r.rating} / 5 ★</span>
                      </div>
                      <p className="mt-1 text-sm text-slate-600">{r.comment}</p>
                      {r.vendor_reply && (
                        <p className="mt-2 rounded-lg bg-slate-50 p-2 text-xs text-slate-600">
                          <span className="font-semibold">Vendor Reply:</span> {r.vendor_reply}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Booking Card */}
          <div className="lg:col-span-1">
            <div className="card sticky top-24 p-6">
              <div className="flex items-baseline justify-between">
                <span className="text-2xl font-extrabold text-slate-900">&#8377;{displayPrice.toLocaleString()}</span>
                <span className="text-xs font-medium text-slate-500">{service.pricing_type.replace('_', ' ')}</span>
              </div>

              {error && <div className="mt-3 rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}
              {feedback && <div className="mt-3 rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{feedback}</div>}

              <form onSubmit={handleBook} className="mt-5 space-y-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Event Type</label>
                  <select value={eventType} onChange={(e) => setEventType(e.target.value)} className="input-field mt-1">
                    {(service.event_types?.length ? service.event_types : ['Marriage', 'Reception', 'Birthday', 'Corporate Events', 'Other Custom Events']).map((et) => (
                      <option key={et} value={et}>{et}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Event Date</label>
                  <input type="date" required value={eventDate} onChange={(e) => setEventDate(e.target.value)} className="input-field mt-1" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Event Location</label>
                  <input required value={eventLocation} onChange={(e) => setEventLocation(e.target.value)} placeholder="Venue / City" className="input-field mt-1" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Estimated Guests</label>
                  <input type="number" min={1} value={guestCount} onChange={(e) => setGuestCount(Number(e.target.value))} className="input-field mt-1" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Booking Method</label>
                  <select value={bookingMethod} onChange={(e) => setBookingMethod(e.target.value as any)} className="input-field mt-1">
                    {service.instant_booking && <option value="INSTANT">Instant Booking (Auto-Confirm)</option>}
                    <option value="REQUEST">Request-Based Booking</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Special Instructions</label>
                  <textarea rows={2} value={instructions} onChange={(e) => setInstructions(e.target.value)} className="input-field mt-1" />
                </div>
                <button type="submit" className="btn-primary w-full">
                  {bookingMethod === 'INSTANT' ? 'Confirm Instant Booking' : 'Submit Booking Request'}
                </button>
              </form>

              <div className="mt-3 grid grid-cols-2 gap-2">
                <button type="button" onClick={handleAddToCart} className="btn-secondary text-xs">
                  <ShoppingCart className="h-3.5 w-3.5" /> Add to Cart
                </button>
                <button type="button" onClick={handleWishlist} className="btn-secondary text-xs">
                  <Heart className="h-3.5 w-3.5" /> Save
                </button>
              </div>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
};
