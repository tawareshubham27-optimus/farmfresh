import { create } from 'zustand';
import * as SecureStore from 'expo-secure-store';
import axios from 'axios';

const API_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface User {
  user_id: string;
  email: string;
  name: string;
  picture?: string;
  phone?: string;
  role: string;
}

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  sessionToken: string | null;
  setUser: (user: User | null) => void;
  setSessionToken: (token: string | null) => Promise<void>;
  login: (sessionToken: string) => Promise<void>;
  logout: () => Promise<void>;
  checkAuth: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  sessionToken: null,

  setUser: (user) => set({ user, isAuthenticated: !!user }),

  setSessionToken: async (token) => {
    if (token) {
      await SecureStore.setItemAsync('session_token', token);
    } else {
      await SecureStore.deleteItemAsync('session_token');
    }
    set({ sessionToken: token });
  },

  login: async (sessionToken) => {
    try {
      await get().setSessionToken(sessionToken);
      const response = await axios.get(`${API_URL}/api/auth/me`, {
        headers: { Authorization: `Bearer ${sessionToken}` },
      });
      set({ user: response.data, isAuthenticated: true, isLoading: false });
    } catch (error) {
      console.error('Login failed:', error);
      await get().setSessionToken(null);
      set({ isLoading: false });
      throw error;
    }
  },

  logout: async () => {
    try {
      const token = await SecureStore.getItemAsync('session_token');
      if (token) {
        await axios.post(`${API_URL}/api/auth/logout`, {}, {
          headers: { Authorization: `Bearer ${token}` },
        });
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      await get().setSessionToken(null);
      set({ user: null, isAuthenticated: false });
    }
  },

  checkAuth: async () => {
    try {
      const token = await SecureStore.getItemAsync('session_token');
      if (!token) {
        set({ isLoading: false, isAuthenticated: false });
        return;
      }

      const response = await axios.get(`${API_URL}/api/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      set({ user: response.data, isAuthenticated: true, sessionToken: token, isLoading: false });
    } catch (error) {
      console.error('Auth check failed:', error);
      await get().setSessionToken(null);
      set({ isLoading: false, isAuthenticated: false });
    }
  },
}));
