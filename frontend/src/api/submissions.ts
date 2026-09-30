import client from './client';
import type { SubmissionResponse, Submission } from '../types';

export const submissionsApi = {
    submit: (data: { exercise_id: string; answer_text: string; lang: string }) =>
        client.post<SubmissionResponse>('/submissions/', data).then(r => r.data),

    list: () =>
        client.get<{ submissions: Submission[]; total: number }>('/submissions/').then(r => r.data),

    get: (submissionId: string) =>
        client.get<Submission>(`/submissions/${submissionId}`).then(r => r.data),
};
