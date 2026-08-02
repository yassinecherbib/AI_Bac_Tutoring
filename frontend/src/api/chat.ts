import client from './client';
import type { ChatMessage } from '../types';

export interface ChatHistoryItem {
    role: 'USER' | 'ASSISTANT';
    content: string;
}

export interface PracticeChatContext {
    year: number;
    exercise_number: number;
    question_text: string;
    topic: string;
    student_answer: string;
}

export interface ChatMessagePayload {
    /** Practice-only context; official answers are intentionally absent. */
    content: string;
    history?: ChatHistoryItem[];
    practice_context?: PracticeChatContext;
}

export const chatApi = {
    // The same client supports persisted regular chats and browser-held practice chats.
    getHistory: (correctionId: string) =>
        client.get<{ messages: ChatMessage[] }>(`/chat/${correctionId}`).then(r => r.data),

    sendMessage: (correctionId: string, payload: string | ChatMessagePayload) =>
        client.post<ChatMessage>(
            `/chat/${correctionId}/message`,
            typeof payload === 'string' ? { content: payload } : payload,
        ).then(r => r.data),
};
