import client from './client';

export interface PracticeCheckResult {
    is_fully_correct: boolean;
    per_option: Record<string, boolean>;
    message: string;
}

export const practiceApi = {
    checkStructured: (year: number, questionId: string, answers: Record<string, string>, clientRequestId: string) =>
        client.post<PracticeCheckResult>(`/practice/${year}/questions/${questionId}/check`, {
            answers,
            client_request_id: clientRequestId,
        }).then(response => response.data),
};
