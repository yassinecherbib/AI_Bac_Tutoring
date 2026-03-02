import client from './client';
import type { ChatMessage } from '../types';

export const chatApi = {
    getHistory: (correctionId: string) =>
        client.get<{ messages: ChatMessage[] }>(`/chat/${correctionId}`).then(r => r.data),

    sendMessage: (correctionId: string, content: string) =>
        client.post<ChatMessage>(`/chat/${correctionId}/message`, { content }).then(r => r.data),
};
