import React, { createContext, useContext, useState, useEffect } from 'react';
import { User, AuthResponse } from '../types';
import api from '../services/api';

export interface FarmerSignupPayload {
  full_name: string;
  email: string;
  password: string;
  society_id: string;
  village: string;
  phone?: string;
  land_acres: number;
  primary_crop: string;
  preferred_language: string;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (email: string, password?: string) => Promise<boolean>;
  signup: (payload: FarmerSignupPayload) => Promise<{ success: boolean; error?: string }>;
  logout: () => void;
  switchRole: (role: 'farmer' | 'staff' | 'admin') => Promise<void>;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('token'));
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const verifyToken = async () => {
      const storedToken = localStorage.getItem('token');
      if (storedToken) {
        try {
          const res = await api.get('/api/auth/me');
          setUser(res.data);
          localStorage.setItem('user', JSON.stringify(res.data));
        } catch {
          logout();
        }
      }
      setLoading(false);
    };
    verifyToken();
  }, []);

  const login = async (email: string, password: string = 'Demo@123'): Promise<boolean> => {
    try {
      const res = await api.post<AuthResponse>('/api/auth/login', { email, password });
      const { access_token, user: loggedUser } = res.data;
      localStorage.setItem('token', access_token);
      localStorage.setItem('user', JSON.stringify(loggedUser));
      setToken(access_token);
      setUser(loggedUser);
      return true;
    } catch (err) {
      console.error('Login failed:', err);
      return false;
    }
  };

  const signup = async (
    payload: FarmerSignupPayload
  ): Promise<{ success: boolean; error?: string }> => {
    try {
      const res = await api.post<AuthResponse>('/api/auth/signup', payload);
      const { access_token, user: createdUser } = res.data;
      localStorage.setItem('token', access_token);
      localStorage.setItem('user', JSON.stringify(createdUser));
      setToken(access_token);
      setUser(createdUser);
      return { success: true };
    } catch (err: any) {
      const detail =
        err?.response?.data?.detail ||
        'Could not create farmer account. Please check your details and try again.';
      return { success: false, error: typeof detail === 'string' ? detail : 'Signup failed' };
    }
  };

  const switchRole = async (role: 'farmer' | 'staff' | 'admin') => {
    const roleEmails = {
      farmer: 'farmer@example.com',
      staff: 'staff@example.com',
      admin: 'admin@example.com',
    };
    await login(roleEmails[role], 'Demo@123');
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, signup, logout, switchRole, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
