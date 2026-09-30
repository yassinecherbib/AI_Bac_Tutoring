import client from './client';
import type { Exercise } from '../types';

export const exercisesApi = {
    list: (params?: { exam_id?: string; topic?: string; year?: number }) =>
        client.get<{ exercises: Exercise[]; total: number }>('/exercises/', { params }).then(r => r.data),

    get: (exerciseId: string) =>
        client.get<Exercise>(`/exercises/${exerciseId}`).then(r => r.data),

    create: (data: {
        exam_id: string;
        exercise_number: number;
        title?: string;
        topic: string;
        question_text: string;
        max_points: number;
    }) =>
        client.post<Exercise>('/exercises/', data).then(r => r.data),

    update: (exerciseId: string, data: Partial<Exercise>) =>
        client.patch<Exercise>(`/exercises/${exerciseId}`, data).then(r => r.data),

    delete: (exerciseId: string) =>
        client.delete(`/exercises/${exerciseId}`),
};
