import api from './client';

export interface ConceptGap {
    concept: string;
    count: number;
    category: 'missing' | 'prerequisite';
}

export interface ConceptGapsResponse {
    total_submissions: number;
    total_corrections: number;
    gaps: ConceptGap[];
}

export async function fetchConceptGaps(): Promise<ConceptGapsResponse> {
    const res = await api.get<ConceptGapsResponse>('/analytics/concept-gaps');
    return res.data;
}
