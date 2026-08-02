import { create } from 'zustand';
import client from '../api/client';
import type { User, AuthTokens } from '../types';

interface AuthStore {
    user: User | null;
    token: string | null;
    isLoading: boolean;
    isInitialized: boolean;
    login: (email: string, password: string) => Promise<void>;
    register: (email: string, password: string, fullName: string) => Promise<void>;
    logout: () => void;
    loadFromStorage: () => Promise<void>;
}

let initializationPromise: Promise<void> | null = null;

export const useAuthStore = create<AuthStore>((set) => ({
    user: null,
    token: null,
    isLoading: false,
    isInitialized: false,

    login: async (email, password) => {
        set({ isLoading: true });
        try {
            const { data } = await client.post<AuthTokens>('/auth/login', { email, password });
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('refresh_token', data.refresh_token);
            set({ user: data.user, token: data.access_token, isLoading: false, isInitialized: true });
        } catch (error) {
            set({ isLoading: false });
            throw error;
        }
    },

    register: async (email, password, fullName) => {
        set({ isLoading: true });
        try {
            const { data } = await client.post<AuthTokens>('/auth/register', {
                email,
                password,
                full_name: fullName,
            });
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('refresh_token', data.refresh_token);
            set({ user: data.user, token: data.access_token, isLoading: false, isInitialized: true });
        } catch (error) {
            set({ isLoading: false });
            throw error;
        }
    },

    logout: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        set({ user: null, token: null, isInitialized: true });
    },

    loadFromStorage: async () => {
        if (initializationPromise) return initializationPromise;

        initializationPromise = (async () => {
            const token = localStorage.getItem('access_token');
            if (token) {
                try {
                    const { data } = await client.get<User>('/auth/me');
                    set({ user: data, token, isInitialized: true });
                } catch (error) {
                    console.error("Auth hydration failed:", error);
                    localStorage.removeItem('access_token');
                    localStorage.removeItem('refresh_token');
                    set({ user: null, token: null, isInitialized: true });
                }
            } else {
                set({ isInitialized: true });
            }
        })();

        return initializationPromise;
    },
}));
