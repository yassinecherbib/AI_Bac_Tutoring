import axios from 'axios';

export interface ApiErrorDetails {
    message: string;
    requestId?: string;
    retryable: boolean;
}

type ErrorDetail = string | {
    message?: unknown;
    request_id?: unknown;
    retryable?: unknown;
};

export function readApiError(error: unknown, fallback = 'Une erreur est survenue.'): ApiErrorDetails {
    const detail: ErrorDetail | undefined = axios.isAxiosError(error)
        ? error.response?.data?.detail
        : undefined;

    if (typeof detail === 'string') {
        return { message: detail, retryable: false };
    }

    if (detail && typeof detail === 'object') {
        return {
            message: typeof detail.message === 'string' ? detail.message : fallback,
            requestId: typeof detail.request_id === 'string' ? detail.request_id : undefined,
            retryable: typeof detail.retryable === 'boolean' ? detail.retryable : true,
        };
    }

    return {
        message: error instanceof Error && error.message ? error.message : fallback,
        retryable: false,
    };
}
