import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../services/api';
import { Navbar } from '../components/Navbar';
import { PasswordInput } from '../components/PasswordInput';

export const CustomerRegisterPage: React.FC = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState<'FORM' | 'OTP'>('FORM');
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    mobile: '',
    password: '',
    confirm_password: '',
    state: '',
    city: '',
    pincode: '',
    accepted_terms: false,
  });
  const [otp, setOtp] = useState('');
  const [devOtpNote, setDevOtpNote] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await api.post('/auth/register/customer', form);
      const otpInfo = res.data.otp_info;
      if (otpInfo?.delivery === 'DEV_OTP_MODE' && otpInfo?.dev_otp) {
        setDevOtpNote(`Development-Only OTP Mode (no email was sent): ${otpInfo.dev_otp}`);
      }
      setMessage(res.data.message);
      setStep('OTP');
    } catch (err: any) {
      setError(err.response?.data?.error || err.message || 'Registration failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.post('/auth/verify-otp', { email: form.email, otp, purpose: 'REGISTER' });
      navigate('/login');
    } catch (err: any) {
      setError(err.response?.data?.error || 'OTP verification failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleResend = async () => {
    setError('');
    try {
      const res = await api.post('/auth/resend-otp', { email: form.email, purpose: 'REGISTER' });
      if (res.data.delivery === 'DEV_OTP_MODE' && res.data.dev_otp) {
        setDevOtpNote(`Development-Only OTP Mode (no email was sent): ${res.data.dev_otp}`);
      }
      setMessage('A new OTP has been generated.');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Could not resend OTP.');
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="mx-auto max-w-xl px-4 py-12">
        <div className="card p-8">
          <h1 className="text-2xl font-extrabold text-slate-900">Customer Registration</h1>
          <p className="mt-1 text-sm text-slate-500">Create your Event Ease account to discover and book</p>

          {error && <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}
          {message && <div className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">{message}</div>}
          {devOtpNote && <div className="mt-3 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs font-semibold text-amber-800">{devOtpNote}</div>}

          {step === 'FORM' ? (
            <form onSubmit={handleRegister} className="mt-6 grid gap-4 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium text-slate-700">Full Name</label>
                <input required className="input-field mt-1" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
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
                <label className="block text-sm font-medium text-slate-700">State</label>
                <input required className="input-field mt-1" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">City</label>
                <input required className="input-field mt-1" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium text-slate-700">Pincode</label>
                <input required className="input-field mt-1" value={form.pincode} onChange={(e) => setForm({ ...form, pincode: e.target.value })} />
              </div>
              <div className="sm:col-span-2">
                <label className="flex items-center gap-2 text-sm text-slate-600">
                  <input type="checkbox" checked={form.accepted_terms} onChange={(e) => setForm({ ...form, accepted_terms: e.target.checked })} />
                  I accept the <Link to="/terms" className="text-brand-600 underline">Terms and Conditions</Link>
                </label>
              </div>
              <div className="sm:col-span-2">
                <button type="submit" disabled={loading} className="btn-primary w-full">
                  {loading ? 'Sending OTP...' : 'Register & Send Email OTP'}
                </button>
              </div>
            </form>
          ) : (
            <form onSubmit={handleVerifyOtp} className="mt-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">Enter 6-Digit Email OTP</label>
                <input required maxLength={6} className="input-field mt-1 text-center text-lg tracking-widest" value={otp} onChange={(e) => setOtp(e.target.value)} placeholder="123456" />
              </div>
              <button type="submit" disabled={loading} className="btn-primary w-full">
                {loading ? 'Verifying...' : 'Verify Email & Activate Account'}
              </button>
              <button type="button" onClick={handleResend} className="btn-secondary w-full">
                Resend OTP
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};
