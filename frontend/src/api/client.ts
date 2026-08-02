import axios from 'axios';
import type { InternalAxiosRequestConfig } from 'axios';

type InstrumentedRequestConfig = InternalAxiosRequestConfig & {
    _startTime?: number;
    _retryCount?: number;
    _retry?: boolean;
};

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

const client = axios.create({
    baseURL: API_BASE,
    headers: { 'Content-Type': 'application/json' },
});

// Only idempotent requests may be replayed after a network disconnect.
// Replaying POST would duplicate database writes or paid AI calls.

// JWT interceptor — attach token to every request
client.interceptors.request.use((config) => {
    // 🔗 URL Normalization: Enforce trailing slashes to avoid 307 Redirects (CORS killers)
    if (config.url && !config.url.endsWith('/') && !config.url.includes('?')) {
        config.url += '/';
    } else if (config.url && config.url.includes('?') && !config.url.split('?')[0].endsWith('/')) {
        const [path, query] = config.url.split('?');
        config.url = `${path}/?${query}`;
    }

    // [STAMP 1] Request Trigger
    (config as InstrumentedRequestConfig)._startTime = performance.now();
    console.log(`%c[STAMP 1] Request Triggered: ${config.method?.toUpperCase()} ${config.url} at ${Date.now() / 1000}`, 'color: #3b82f6; font-weight: bold');

    const token = localStorage.getItem('access_token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

client.interceptors.response.use(
    (response) => {
        // [STAMP 6] Client receives/renders
        const startTime = (response.config as InstrumentedRequestConfig)._startTime;
        const duration = performance.now() - (startTime ?? performance.now());
        console.log(`%c[STAMP 6] Response Received at ${Date.now() / 1000} (Roundtrip: ${duration.toFixed(2)}ms)`, 'color: #10b981; font-weight: bold');
        return response;
    },
    async (error) => {
        const { response } = error;
        const config = error.config as InstrumentedRequestConfig | undefined;

        // Retry only idempotent requests. Automatically replaying a POST can
        // duplicate messages, database writes, and paid AI calls.
        const method = (config?.method || 'get').toLowerCase();
        const canRetrySafely = ['get', 'head', 'options'].includes(method);
        if (!response && config && canRetrySafely) {
            config._retryCount = config._retryCount || 0;
            if (config._retryCount < 3) {
                config._retryCount += 1;
                const delay = Math.pow(2, config._retryCount) * 1000;
                console.warn(`[Axios] Network error. Retrying in ${delay}ms... (Attempt ${config._retryCount})`);
                await new Promise(resolve => setTimeout(resolve, delay));
                return client(config);
            }
        }

        // 2. Auth handling
        if (response?.status === 401 && config) {
            const refreshToken = localStorage.getItem('refresh_token');
            if (refreshToken && !config._retry) {
                config._retry = true;
                try {
                    const res = await axios.post(`${API_BASE}/auth/refresh`, {
                        refresh_token: refreshToken,
                    });
                    const { access_token, refresh_token } = res.data;
                    localStorage.setItem('access_token', access_token);
                    localStorage.setItem('refresh_token', refresh_token);
                    config.headers.Authorization = `Bearer ${access_token}`;
                    return client(config);
                } catch {
                    localStorage.removeItem('access_token');
                    localStorage.removeItem('refresh_token');
                    window.location.href = '/auth/login';
                }
            }
        }
        return Promise.reject(error);
    }
);

export default client;
