import React from 'react';
import { Navbar } from '../components/Navbar';
import { Footer } from '../components/Footer';

interface InfoProps {
  title: string;
  subtitle: string;
  sections: { heading: string; body: string }[];
}

const InfoLayout: React.FC<InfoProps> = ({ title, subtitle, sections }) => (
  <div className="min-h-screen flex flex-col bg-slate-50">
    <Navbar />
    <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-12 sm:px-6">
      <h1 className="text-3xl font-extrabold text-slate-900">{title}</h1>
      <p className="mt-2 text-slate-600">{subtitle}</p>
      <div className="mt-8 space-y-6">
        {sections.map((s) => (
          <div key={s.heading} className="card p-6">
            <h2 className="text-lg font-bold text-slate-900">{s.heading}</h2>
            <p className="mt-2 text-sm text-slate-600 leading-relaxed">{s.body}</p>
          </div>
        ))}
      </div>
    </main>
    <Footer />
  </div>
);

export const AboutPage: React.FC = () => (
  <InfoLayout
    title="About Event Ease"
    subtitle="One Platform for Every Event Need."
    sections={[
      { heading: 'Our Mission', body: 'Event Ease connects families, students, and organizations with admin-verified event service providers and rental equipment vendors across India.' },
      { heading: 'How We Ensure Quality', body: 'Every vendor undergoes email verification and admin approval before their listings appear publicly. Reviews are accepted only from verified completed bookings.' },
    ]}
  />
);

export const ContactPage: React.FC = () => (
  <InfoLayout
    title="Contact Information"
    subtitle="Reach the Event Ease support and vendor onboarding team."
    sections={[
      { heading: 'Customer & Vendor Support', body: 'Email: support@eventease.local | Hours: Monday – Saturday, 9:00 AM to 7:00 PM IST.' },
      { heading: 'Registered Office', body: 'Event Ease Marketplace Technologies, Jubilee Hills, Hyderabad, Telangana 500033.' },
    ]}
  />
);

export const HelpSupportPage: React.FC = () => (
  <InfoLayout
    title="Help & Support"
    subtitle="Frequently asked questions and ticket support."
    sections={[
      { heading: 'Booking & Rentals', body: 'Instant bookings confirm immediately when vendor availability is open. Request-based bookings are reviewed by the vendor within 48 hours.' },
      { heading: 'Need Direct Assistance?', body: 'Log in to your Customer or Vendor dashboard and open the Help & Support section to submit a tracked support ticket.' },
    ]}
  />
);

export const PrivacyPolicyPage: React.FC = () => (
  <InfoLayout
    title="Privacy Policy"
    subtitle="How Event Ease handles and protects your account data."
    sections={[
      { heading: 'Data Collection', body: 'We collect only the information required to verify your account, process bookings, and enable communication between customers and vendors.' },
      { heading: 'Security', body: 'Passwords and OTP codes are securely hashed. Role-based access control ensures users only access their own records.' },
    ]}
  />
);

export const TermsPage: React.FC = () => (
  <InfoLayout
    title="Terms & Conditions"
    subtitle="Platform rules for customers and vendors."
    sections={[
      { heading: 'Customer Responsibilities', body: 'Provide accurate event dates, locations, and guest counts. Rental equipment must be returned in accordance with the vendor damage policy.' },
      { heading: 'Vendor Responsibilities', body: 'Maintain accurate availability and inventory counts. Only admin-approved vendors may publish public listings.' },
    ]}
  />
);
