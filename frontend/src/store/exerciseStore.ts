import { create } from 'zustand';
import type { Lang } from '../types';

interface ExerciseStore {
    lang: Lang;
    setLang: (lang: Lang) => void;
}

export const useExerciseStore = create<ExerciseStore>((set) => ({
    lang: 'FR',
    setLang: (lang) => set({ lang }),
}));
