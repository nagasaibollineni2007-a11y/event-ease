import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { Navbar } from '../components/Navbar';
import { PasswordInput } from '../components/PasswordInput';

export const ForgotResetPasswordPage: React.FC = () => {
  const [step, setStep] = useState<'FORGOT' | 'RESET' | 'DONE'>('FORGOT');
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [info, setInfo] = useState('');
  const [error, setError] = useState('');

  const handleForgot = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const res = await api.post('/auth/forgot-password', { email });
      if (res.data.dev_reset_token) {
        setInfo(`Development-Only Reset Token (no email was sent): ${res.data.dev_reset_token}`);
      } else {
        setInfo(res.data.message);
      }
      setStep('RESET');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Request failed.');
    }
  };

  const handleReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      await api.post('/auth/reset-password', {
        token,
        new_password: newPassword,
        confirm_password: confirmPassword,
      });
      setStep('DONE');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Password reset failed.');
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="mx-auto max-w-md px-4 py-14">
        <div className="card p-8">
          <h1 className="text-2xl font-extrabold text-slate-900">Reset Password</h1>
          {error && <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}
          {info && <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs font-semibold text-amber-800 break-all">{info}</div>}

          {step === 'FORGOT' && (
            <form onSubmit={handleForgot} className="mt-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">Registered Email</label>
                <input type="email" required className="input-field mt-1" value={email} onChange={(e) => setEmail(e.target.value)} />
              </div>
              <button type="submit" className="btn-primary w-full">Request Password Reset</button>
            </form>
          )}

          {step === 'RESET' && (
            <form onSubmit={handleReset} className="mt-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">Reset Token</label>
                <input required className="input-field mt-1" value={token} onChange={(e) => setToken(e.target.value)} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">New Password</label>
                <PasswordInput required className="mt-1" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">Confirm Password</label>
                <PasswordInput required className="mt-1" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} />
              </div>
              <button type="submit" className="btn-primary w-full">Reset Password</button>
            </form>
          )}

          {step === 'DONE' && (
            <div className="mt-6 text-center">
              <p className="text-sm text-emerald-700 font-semibold">Password updated successfully!</p>
              <Link to="/login" className="btn-primary mt-4">Back to Login</Link>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
