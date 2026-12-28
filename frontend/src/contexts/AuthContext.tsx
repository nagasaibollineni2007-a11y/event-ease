import React, { createContext, useContext, useEffect, useState } from 'react';
import api from '../services/api';
import { User, UserRole } from '../types';

interface AuthContextValue {
  user: User | null;
  profile: any;
  loading: boolean;
  login: (email: string, password: string, rememberMe?: boolean) => Promise<User>;
  logout: () => void;
  refreshUser: () => Promise<void>;
  getDashboardPath: (role?: UserRole) => string;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = async () => {
    const token = localStorage.getItem('ee_access_token');
    if (!token) {
      setUser(null);
      setProfile(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get('/auth/me');
      setUser(res.data.user);
      setProfile(res.data.profile);
    } catch {
      localStorage.removeItem('ee_access_token');
      localStorage.removeItem('ee_refresh_token');
      setUser(null);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshUser();
  }, []);

  const login = async (email: string, password: string, rememberMe = false): Promise<User> => {
    const res = await api.post('/auth/login', {
      email,
      password,
      remember_me: rememberMe,
    });
    localStorage.setItem('ee_access_token', res.data.access_token);
    localStorage.setItem('ee_refresh_token', res.data.refresh_token);
    setUser(res.data.user);
    setProfile(res.data.profile);
    return res.data.user;
  };

  const logout = () => {
    localStorage.removeItem('ee_access_token');
    localStorage.removeItem('ee_refresh_token');
    setUser(null);
    setProfile(null);
  };

  const getDashboardPath = (role?: UserRole) => {
    const r = role || user?.role;
    if (r === 'ADMIN') return '/admin';
    if (r === 'VENDOR') return '/vendor';
    return '/customer';
  };

  return (
    <AuthContext.Provider
      value={{ user, profile, loading, login, logout, refreshUser, getDashboardPath }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
};
