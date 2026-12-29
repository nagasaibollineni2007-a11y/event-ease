import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { Navbar } from '../components/Navbar';
import { PasswordInput } from '../components/PasswordInput';

export const VendorRegisterPage: React.FC = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState<'FORM' | 'OTP' | 'DONE'>('FORM');
  const [form, setForm] = useState({
    business_name: '',
    owner_name: '',
    email: '',
    mobile: '',
    password: '',
    confirm_password: '',
    business_category: 'Catering',
    business_description: '',
    business_address: '',
    city: '',
    state: '',
    pincode: '',
    service_locations: '',
  });
  const [otp, setOtp] = useState('');
  const [devOtpNote, setDevOtpNote] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await api.post('/auth/register/vendor', form);
      const otpInfo = res.data.otp_info;
      if (otpInfo?.delivery === 'DEV_OTP_MODE' && otpInfo?.dev_otp) {
        setDevOtpNote(`Development-Only OTP Mode (no email was sent): ${otpInfo.dev_otp}`);
      }
      setStep('OTP');
    } catch (err: any) {
      setError(err.response?.data?.error || err.message || 'Vendor registration failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleVerify = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.post('/auth/verify-otp', { email: form.email, otp, purpose: 'REGISTER' });
      setStep('DONE');
    } catch (err: any) {
      setError(err.response?.data?.error || 'OTP verification failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="mx-auto max-w-2xl px-4 py-12">
        <div className="card p-8">
          <h1 className="text-2xl font-extrabold text-slate-900">Vendor Business Registration</h1>
          <p className="mt-1 text-sm text-slate-500">
            Verify your email and submit your business for Admin approval before publishing listings.
          </p>

          {error && <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}
          {devOtpNote && <div className="mt-3 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs font-semibold text-amber-800">{devOtpNote}</div>}

          {step === 'FORM' && (
            <form onSubmit={handleSubmit} className="mt-6 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-sm font-medium text-slate-700">Business Name</label>
                <input required className="input-field mt-1" value={form.business_name} onChange={(e) => setForm({ ...form, business_name: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Owner Name</label>
                <input required className="input-field mt-1" value={form.owner_name} onChange={(e) => setForm({ ...form, owner_name: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Email Address</label>
                <input type="email" required className="input-field mt-1" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Mobile Number</label>
                <input required className="input-field mt-1" value={form.mobile} onChange={(e) => setForm({ ...form, mobile: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Password</label>
                <PasswordInput required className="mt-1" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Confirm Password</label>
                <PasswordInput required className="mt-1" value={form.confirm_password} onChange={(e) => setForm({ ...form, confirm_password: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Business Category</label>
                <input required className="input-field mt-1" value={form.business_category} onChange={(e) => setForm({ ...form, business_category: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Service Locations</label>
                <input required className="input-field mt-1" placeholder="e.g. Hyderabad, Secunderabad" value={form.service_locations} onChange={(e) => setForm({ ...form, service_locations: e.target.value })} />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium text-slate-700">Business Description</label>
                <textarea required rows={3} className="input-field mt-1" value={form.business_description} onChange={(e) => setForm({ ...form, business_description: e.target.value })} />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium text-slate-700">Business Address</label>
                <input required className="input-field mt-1" value={form.business_address} onChange={(e) => setForm({ ...form, business_address: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">City</label>
                <input required className="input-field mt-1" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">State</label>
                <input required className="input-field mt-1" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium text-slate-700">Pincode</label>
                <input required className="input-field mt-1" value={form.pincode} onChange={(e) => setForm({ ...form, pincode: e.target.value })} />
              </div>
              <div className="sm:col-span-2">
                <button type="submit" disabled={loading} className="btn-primary w-full">
                  {loading ? 'Submitting...' : 'Submit & Send Verification OTP'}
                </button>
              </div>
            </form>
          )}

          {step === 'OTP' && (
            <form onSubmit={handleVerify} className="mt-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">Enter 6-Digit Email OTP</label>
                <input required maxLength={6} className="input-field mt-1 text-center text-lg tracking-widest" value={otp} onChange={(e) => setOtp(e.target.value)} />
              </div>
              <button type="submit" disabled={loading} className="btn-primary w-full">
                {loading ? 'Verifying...' : 'Verify Email'}
              </button>
            </form>
          )}

          {step === 'DONE' && (
            <div className="mt-6 rounded-xl border border-emerald-200 bg-emerald-50 p-6 text-center">
              <h2 className="text-lg font-bold text-emerald-900">Application Submitted (Pending Approval)</h2>
              <p className="mt-2 text-sm text-emerald-700">
                Your email is verified. An administrator will review your vendor profile before you can publish public listings.
              </p>
              <button onClick={() => navigate('/login')} className="btn-primary mt-4">
                Go to Login
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
