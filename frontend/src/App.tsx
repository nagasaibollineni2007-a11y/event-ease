import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { LanguageProvider } from './contexts/LanguageContext';
import { ProtectedRoute } from './routes/ProtectedRoute';
import { WelcomePage } from './pages/WelcomePage';
import { LoginPage } from './pages/LoginPage';
import { CustomerRegisterPage } from './pages/CustomerRegisterPage';
import { VendorRegisterPage } from './pages/VendorRegisterPage';
import { ForgotResetPasswordPage } from './pages/ForgotResetPasswordPage';
import { ExploreServicesPage } from './pages/ExploreServicesPage';
import { ServiceDetailPage } from './pages/ServiceDetailPage';
import { RentAndBuyPage } from './pages/RentAndBuyPage';
import { ProductDetailPage } from './pages/ProductDetailPage';
import { CompareVendorsPage } from './pages/CompareVendorsPage';
import { VendorPublicProfilePage } from './pages/VendorPublicProfilePage';
import { CustomerDashboard } from './pages/CustomerDashboard';
import { VendorDashboard } from './pages/VendorDashboard';
import { AdminDashboard } from './pages/AdminDashboard';
import { AIAssistantWidget } from './components/AIAssistantWidget';
import {
  AboutPage,
  ContactPage,
  HelpSupportPage,
  PrivacyPolicyPage,
  TermsPage,
} from './pages/StaticPages';

export const App: React.FC = () => (
  <LanguageProvider>
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<WelcomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register/customer" element={<CustomerRegisterPage />} />
          <Route path="/register/vendor" element={<VendorRegisterPage />} />
          <Route path="/forgot-password" element={<ForgotResetPasswordPage />} />
          <Route path="/services" element={<ExploreServicesPage />} />
          <Route path="/services/:id" element={<ServiceDetailPage />} />
          <Route path="/rent-buy" element={<RentAndBuyPage />} />
          <Route path="/rent-buy/:id" element={<ProductDetailPage />} />
          <Route path="/compare" element={<CompareVendorsPage />} />
          <Route path="/vendors/:id" element={<VendorPublicProfilePage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/contact" element={<ContactPage />} />
          <Route path="/help" element={<HelpSupportPage />} />
          <Route path="/privacy" element={<PrivacyPolicyPage />} />
          <Route path="/terms" element={<TermsPage />} />

          <Route
            path="/customer/*"
            element={
              <ProtectedRoute allowedRoles={['CUSTOMER']}>
                <CustomerDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/vendor/*"
            element={
              <ProtectedRoute allowedRoles={['VENDOR']}>
                <VendorDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/*"
            element={
              <ProtectedRoute allowedRoles={['ADMIN']}>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
        <AIAssistantWidget />
      </BrowserRouter>
    </AuthProvider>
  </LanguageProvider>
);

export default App;
