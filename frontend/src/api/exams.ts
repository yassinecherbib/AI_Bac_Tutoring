import client from './client';
import type { Exam } from '../types';

export const examsApi = {
    list: (params?: { year?: number; session?: string; section?: string }) =>
        client.get<{ exams: Exam[]; total: number }>('/exams/', { params }).then(r => r.data),

    get: (examId: string) =>
        client.get<Exam>(`/exams/${examId}`).then(r => r.data),

    create: (data: { year: number; session: string; section: string; description?: string }) =>
        client.post<Exam>('/exams/', data).then(r => r.data),

    update: (examId: string, data: Partial<Exam>) =>
        client.patch<Exam>(`/exams/${examId}`, data).then(r => r.data),

    delete: (examId: string) =>
        client.delete(`/exams/${examId}`),
};
