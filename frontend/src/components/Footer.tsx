import React from 'react';
import { Link } from 'react-router-dom';
import { CalendarHeart } from 'lucide-react';

export const Footer: React.FC = () => (
  <footer className="border-t border-slate-200 bg-slate-900 text-slate-300">
    <div className="mx-auto grid max-w-7xl gap-8 px-4 py-12 sm:px-6 md:grid-cols-4">
      <div>
        <div className="flex items-center gap-2 text-white">
          <CalendarHeart className="h-5 w-5 text-brand-500" />
          <span className="text-lg font-extrabold">EVENT EASE</span>
        </div>
        <p className="mt-3 text-sm text-slate-400">
          One Platform for Every Event Need. Discover verified event services, rent equipment, and plan stress-free celebrations.
        </p>
      </div>
      <div>
        <h4 className="text-sm font-semibold text-white">Marketplace</h4>
        <ul className="mt-3 space-y-2 text-sm">
          <li><Link to="/services" className="hover:text-white">Explore Services</Link></li>
          <li><Link to="/rent-buy" className="hover:text-white">Rent &amp; Buy Equipment</Link></li>
          <li><Link to="/compare" className="hover:text-white">Compare Vendors</Link></li>
        </ul>
      </div>
      <div>
        <h4 className="text-sm font-semibold text-white">Get Started</h4>
        <ul className="mt-3 space-y-2 text-sm">
          <li><Link to="/register/customer" className="hover:text-white">Customer Registration</Link></li>
          <li><Link to="/register/vendor" className="hover:text-white">Vendor Registration</Link></li>
          <li><Link to="/login" className="hover:text-white">Account Login</Link></li>
        </ul>
      </div>
      <div>
        <h4 className="text-sm font-semibold text-white">Company &amp; Support</h4>
        <ul className="mt-3 space-y-2 text-sm">
          <li><Link to="/about" className="hover:text-white">About Us</Link></li>
          <li><Link to="/contact" className="hover:text-white">Contact Information</Link></li>
          <li><Link to="/help" className="hover:text-white">Help &amp; Support</Link></li>
          <li><Link to="/privacy" className="hover:text-white">Privacy Policy</Link></li>
          <li><Link to="/terms" className="hover:text-white">Terms &amp; Conditions</Link></li>
        </ul>
      </div>
    </div>
    <div className="border-t border-slate-800 py-4 text-center text-xs text-slate-500">
      &copy; {new Date().getFullYear()} EVENT EASE. All rights reserved.
    </div>
  </footer>
);
