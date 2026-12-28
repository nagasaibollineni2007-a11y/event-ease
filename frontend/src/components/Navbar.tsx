import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { CalendarHeart, Globe, Menu, X } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const Navbar: React.FC = () => {
  const { user, logout, getDashboardPath } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-600 text-white shadow-sm">
            <CalendarHeart className="h-5 w-5" />
          </div>
          <div>
            <span className="block text-lg font-extrabold tracking-tight text-slate-900">
              {t('brand')}
            </span>
            <span className="hidden text-[11px] font-medium text-slate-500 sm:block">
              {t('tagline')}
            </span>
          </div>
        </Link>

        <nav className="hidden items-center gap-6 md:flex">
          <Link to="/services" className="text-sm font-medium text-slate-700 hover:text-brand-600">
            {t('nav.exploreServices')}
          </Link>
          <Link to="/rent-buy" className="text-sm font-medium text-slate-700 hover:text-brand-600">
            {t('nav.rentAndBuy')}
          </Link>
          <Link to="/compare" className="text-sm font-medium text-slate-700 hover:text-brand-600">
            {t('nav.compare')}
          </Link>

          <div className="flex items-center gap-1.5 rounded-lg border border-slate-200 px-2 py-1">
            <Globe className="h-3.5 w-3.5 text-slate-500" />
            <select
              aria-label="Language"
              value={lang}
              onChange={(e) => setLang(e.target.value as any)}
              className="bg-transparent text-xs font-medium text-slate-700 focus:outline-none"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు</option>
              <option value="ta">தமிழ்</option>
              <option value="hi">हिन्दी</option>
            </select>
          </div>

          {user ? (
            <div className="flex items-center gap-3">
              <Link to={getDashboardPath()} className="btn-primary">
                {t('nav.dashboard')}
              </Link>
              <button
                onClick={() => {
                  logout();
                  navigate('/');
                }}
                className="btn-secondary"
              >
                {t('nav.logout')}
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2.5">
              <Link to="/login" className="text-sm font-semibold text-slate-700 hover:text-brand-600 px-2">
                {t('nav.login')}
              </Link>
              <Link to="/register/customer" className="btn-secondary">
                {t('nav.registerCustomer')}
              </Link>
              <Link to="/register/vendor" className="btn-primary">
                {t('nav.registerVendor')}
              </Link>
            </div>
          )}
        </nav>

        <button
          onClick={() => setOpen(!open)}
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
          aria-label="Toggle menu"
        >
          {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 md:hidden space-y-3">
          <Link to="/services" onClick={() => setOpen(false)} className="block text-sm font-medium text-slate-700">
            {t('nav.exploreServices')}
          </Link>
          <Link to="/rent-buy" onClick={() => setOpen(false)} className="block text-sm font-medium text-slate-700">
            {t('nav.rentAndBuy')}
          </Link>
          <Link to="/compare" onClick={() => setOpen(false)} className="block text-sm font-medium text-slate-700">
            {t('nav.compare')}
          </Link>
          {user ? (
            <>
              <Link to={getDashboardPath()} onClick={() => setOpen(false)} className="btn-primary w-full">
                {t('nav.dashboard')}
              </Link>
              <button
                onClick={() => {
                  logout();
                  setOpen(false);
                  navigate('/');
                }}
                className="btn-secondary w-full"
              >
                {t('nav.logout')}
              </button>
            </>
          ) : (
            <div className="grid gap-2 pt-2">
              <Link to="/login" onClick={() => setOpen(false)} className="btn-secondary w-full">
                {t('nav.login')}
              </Link>
              <Link to="/register/customer" onClick={() => setOpen(false)} className="btn-secondary w-full">
                {t('nav.registerCustomer')}
              </Link>
              <Link to="/register/vendor" onClick={() => setOpen(false)} className="btn-primary w-full">
                {t('nav.registerVendor')}
              </Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
};
