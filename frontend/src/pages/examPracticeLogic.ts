import type { PracticeQuestion } from '../types';

export interface CheckResult {
    isFullyCorrect: boolean;
    perOption: Record<string, boolean>;
    amirMessage: string;
}

export interface ChatFailure {
    content: string;
    message: string;
    requestId?: string;
    retryable: boolean;
}

export interface PracticeExamMeta {
    year: number;
    title: string;
    subtitle: string;
    duration: string;
    coefficient: number | string;
    totalPoints: number;
}

export function isPracticeExamMeta(value: unknown): value is PracticeExamMeta {
    if (!value || typeof value !== 'object') return false;
    const meta = value as Record<string, unknown>;
    return typeof meta.year === 'number'
        && typeof meta.title === 'string'
        && typeof meta.subtitle === 'string'
        && typeof meta.duration === 'string'
        && (typeof meta.coefficient === 'number' || typeof meta.coefficient === 'string')
        && typeof meta.totalPoints === 'number';
}

export function checkLocally(
    question: PracticeQuestion,
    vfAnswers: Record<string, string>,
    fillAnswers: Record<string, string>,
): CheckResult | null {
    if (!question.correctAnswers) return null;

    if (question.type === 'vrai_faux') {
        const perOption: Record<string, boolean> = {};
        let allCorrect = true;

        for (const option of question.options || []) {
            const student = vfAnswers[option.id];
            const correct = question.correctAnswers[option.id];
            if (!student) {
                allCorrect = false;
                continue;
            }
            const isRight = student === correct;
            perOption[option.id] = isRight;
            if (!isRight) allCorrect = false;
        }

        const isFullyCorrect = allCorrect
            && Object.keys(perOption).length === (question.options?.length ?? 0);
        let amirMessage: string;

        if (isFullyCorrect) {
            amirMessage = `🎉 Félicitations ! Toutes tes réponses sont correctes.\n\n`
                + `Voici un rappel des bonnes réponses :\n`
                + (question.options || [])
                    .map(option => `• ${option.label} → **${question.correctAnswers![option.id]}**`)
                    .join('\n');
        } else if (Object.keys(perOption).length === 0) {
            amirMessage = `⚠️ Tu n'as pas encore répondu à toutes les propositions.`;
        } else {
            const firstWrong = question.options?.find(option => perOption[option.id] === false);
            const wrongCount = Object.values(perOption).filter(isRight => !isRight).length;
            amirMessage = `Il y a **${wrongCount}** erreur${wrongCount > 1 ? 's' : ''} dans tes réponses. 🧐\n\n`
                + (firstWrong
                    ? `Regarde bien la proposition : "${firstWrong.label}".\n`
                    + `Est-ce que tu es sûr de ton choix ? Réfléchis à la définition du concept en question ou aux conditions d'exécution de ce code.\n\n`
                    : '')
                + `Essaie de corriger les éléments en rouge et soumets à nouveau !`;
        }

        return { isFullyCorrect, perOption, amirMessage };
    }

    if (question.type === 'fill_table') {
        const perOption: Record<string, boolean> = {};
        let allCorrect = true;
        const wrong: string[] = [];

        for (const option of question.options || []) {
            const student = (fillAnswers[option.id] || '').trim();
            const correct = question.correctAnswers[option.id];
            if (!student) {
                allCorrect = false;
                continue;
            }
            const isRight = student === correct;
            perOption[option.id] = isRight;
            if (!isRight) {
                allCorrect = false;
                wrong.push(`${option.label} : ta réponse est **${student}**, la bonne valeur est **${correct}**`);
            }
        }

        const isFullyCorrect = allCorrect
            && Object.keys(perOption).length === (question.options?.length ?? 0);
        const amirMessage = isFullyCorrect
            ? `🎉 Parfait ! Toutes les valeurs du tableau sont correctes.`
            : `Voici les corrections :\n\n${wrong.map(item => `• ${item}`).join('\n')}`;
        return { isFullyCorrect, perOption, amirMessage };
    }

    return null;
}

export function buildAnswerText(
    question: PracticeQuestion,
    vfAnswers: Record<string, string>,
    fillAnswers: Record<string, string>,
    textAnswers: Record<string, string>,
): string {
    if (question.type === 'vrai_faux') {
        return (question.options || [])
            .map(option => `${option.label}: ${vfAnswers[option.id] || '(non répondu)'}`)
            .join('\n');
    }
    if (question.type === 'fill_table') {
        return (question.options || [])
            .map(option => `${option.label} ${fillAnswers[option.id] || '(non répondu)'}`)
            .join('\n');
    }
    return textAnswers[question.id] || '';
}

export function formatPracticeQuestion(question: PracticeQuestion): string {
    return question.codeBlock
        ? `${question.questionText}\n\n${question.codeBlock}`
        : question.questionText;
}

export function getPracticeExerciseNumber(question: PracticeQuestion): number {
    return Number(
        question.exerciseLabel.match(/\d+/)?.[0]
        ?? question.id.match(/ex(\d+)/)?.[1]
        ?? 1,
    );
}

export function buildPracticeId(year: number, questionId: string): string {
    return `practice-${year}-${questionId}`;
}
