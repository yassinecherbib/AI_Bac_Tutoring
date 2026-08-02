import { useEffect, useState, useMemo } from 'react';
import { Link, useParams } from 'react-router-dom';
import axios from 'axios';
import { chatApi } from '../api/chat';
import { submissionsApi } from '../api/submissions';
import { useAuthStore } from '../store/authStore';
import { useExerciseStore } from '../store/exerciseStore';
import type { PracticeQuestion, ChatMessage } from '../types';

/* ───── Types ───── */

interface CheckResult {
    isFullyCorrect: boolean;
    /** per option-id: true = correct, false = wrong, undefined = not checkable */
    perOption: Record<string, boolean>;
    amirMessage: string;
}

interface ChatFailure {
    content: string;
    message: string;
    requestId?: string;
    retryable: boolean;
}

interface PracticeExamMeta {
    year: number;
    title: string;
    subtitle: string;
    duration: string;
    coefficient: number | string;
    totalPoints: number;
}

type QuestionPackModule = Record<string, unknown>;

const QUESTION_PACK_LOADERS = import.meta.glob<QuestionPackModule>(
    '../data/bac*Questions.ts',
);
const EMPTY_QUESTIONS: PracticeQuestion[] = [];

function isPracticeExamMeta(value: unknown): value is PracticeExamMeta {
    if (!value || typeof value !== 'object') return false;
    const meta = value as Record<string, unknown>;
    return typeof meta.year === 'number'
        && typeof meta.title === 'string'
        && typeof meta.subtitle === 'string'
        && typeof meta.duration === 'string'
        && (typeof meta.coefficient === 'number' || typeof meta.coefficient === 'string')
        && typeof meta.totalPoints === 'number';
}

/* ───── Local correctness checker ─────────────────────────────────────────────
   For structured questions (vrai_faux, fill_table) we compare against the
   correctAnswers stored in the question data — no network call needed.
   For text/code we return null and let the RAG backend handle it.
────────────────────────────────────────────────────────────────────────────── */

function checkLocally(
    q: PracticeQuestion,
    vfAnswers: Record<string, string>,
    fillAnswers: Record<string, string>,
): CheckResult | null {
    if (!q.correctAnswers) return null;

    if (q.type === 'vrai_faux') {
        const perOption: Record<string, boolean> = {};
        let allCorrect = true;
        const wrongOpts: string[] = [];

        for (const opt of q.options || []) {
            const student = vfAnswers[opt.id];
            const correct = q.correctAnswers[opt.id];
            if (!student) { allCorrect = false; continue; }
            const isRight = student === correct;
            perOption[opt.id] = isRight;
            if (!isRight) {
                allCorrect = false;
                wrongOpts.push(`"${opt.label}" : la bonne réponse est **${correct}**`);
            }
        }

        const isFullyCorrect = allCorrect && Object.keys(perOption).length === (q.options?.length ?? 0);

        let amirMessage: string;
        if (isFullyCorrect) {
            amirMessage = `🎉 Félicitations ! Toutes tes réponses sont correctes.\n\n`
                + `Voici un rappel des bonnes réponses :\n`
                + (q.options || []).map(o => `• ${o.label} → **${q.correctAnswers![o.id]}**`).join('\n');
        } else {
            if (Object.keys(perOption).length === 0) {
                amirMessage = `⚠️ Tu n'as pas encore répondu à toutes les propositions.`;
            } else {
                // Socratic approach: hint instead of full correction
                const firstWrong = q.options?.find(o => perOption[o.id] === false);
                const wrongCount = wrongOpts.length;
                
                amirMessage = `Il y a **${wrongCount}** erreur${wrongCount > 1 ? 's' : ''} dans tes réponses. 🧐\n\n`
                    + (firstWrong 
                        ? `Regarde bien la proposition : "${firstWrong.label}".\n`
                        + `Est-ce que tu es sûr de ton choix ? Réfléchis à la définition du concept en question ou aux conditions d'exécution de ce code.\n\n`
                        : "")
                    + `Essaie de corriger les éléments en rouge et soumets à nouveau !`;
            }
        }

        return { isFullyCorrect, perOption, amirMessage };
    }

    if (q.type === 'fill_table') {
        const perOption: Record<string, boolean> = {};
        let allCorrect = true;
        const wrong: string[] = [];

        for (const opt of q.options || []) {
            const student = (fillAnswers[opt.id] || '').trim();
            const correct = q.correctAnswers[opt.id];
            if (!student) { allCorrect = false; continue; }
            const isRight = student === correct;
            perOption[opt.id] = isRight;
            if (!isRight) {
                allCorrect = false;
                wrong.push(`${opt.label} : ta réponse est **${student}**, la bonne valeur est **${correct}**`);
            }
        }

        const isFullyCorrect = allCorrect && Object.keys(perOption).length === (q.options?.length ?? 0);

        const amirMessage = isFullyCorrect
            ? `🎉 Parfait ! Toutes les valeurs du tableau sont correctes.`
            : `Voici les corrections :\n\n`
            + wrong.map(w => `• ${w}`).join('\n');

        return { isFullyCorrect, perOption, amirMessage };
    }

    return null;
}

/* ───── Build answer string for the backend ─────────────────────────────── */

function buildAnswerText(
    q: PracticeQuestion,
    vfAnswers: Record<string, string>,
    fillAnswers: Record<string, string>,
    textAnswers: Record<string, string>,
): string {
    if (q.type === 'vrai_faux') {
        return (q.options || [])
            .map((opt) => `${opt.label}: ${vfAnswers[opt.id] || '(non répondu)'}`)
            .join('\n');
    }
    if (q.type === 'fill_table') {
        return (q.options || [])
            .map((opt) => `${opt.label} ${fillAnswers[opt.id] || '(non répondu)'}`)
            .join('\n');
    }
    return textAnswers[q.id] || '';
}

/* ═══════════════════════════════════════════════════════════════════════════
   COMPONENT
═══════════════════════════════════════════════════════════════════════════ */

export function ExamPracticePage() {
    const { year: yearParam } = useParams<{ year: string }>();
    const [pack, setPack] = useState<{
        questions: PracticeQuestion[];
        meta: PracticeExamMeta;
    } | null>(null);
    const [isDataLoading, setIsDataLoading] = useState(true);

    useEffect(() => {
        let isMounted = true;
        setIsDataLoading(true);
        const year = yearParam || '2019';
        const loadPack = QUESTION_PACK_LOADERS[`../data/bac${year}Questions.ts`];

        if (!loadPack) {
            setPack(null);
            setIsDataLoading(false);
            return () => { isMounted = false; };
        }

        loadPack()
            .then(module => {
                if (!isMounted) return;
                // Modules use export const BAC_YEAR_QUESTIONS and BAC_YEAR_META
                const questions = module[`BAC_${year}_QUESTIONS`];
                const meta = module[`BAC_${year}_META`];
                if (!Array.isArray(questions) || !isPracticeExamMeta(meta)) {
                    throw new Error(`Invalid BAC ${year} question pack`);
                }
                setPack({ questions: questions as PracticeQuestion[], meta });
                setIsDataLoading(false);
            })
            .catch(err => {
                console.error("Failed to load question pack:", err);
                if (isMounted) setIsDataLoading(false);
            });

        return () => { isMounted = false; };
    }, [yearParam]);

    const questions = pack?.questions ?? EMPTY_QUESTIONS;
    const { user } = useAuthStore();
    const { lang } = useExerciseStore();

    /* ─── Navigation ─── */
    const [currentIdx, setCurrentIdx] = useState(0);
    const [selectedQuestions, setSelectedQuestions] = useState<Set<string>>(new Set());
    const [showSelector, setShowSelector] = useState(true);

    /* ─── Answer state ─── */
    const [vfAnswers, setVfAnswers] = useState<Record<string, Record<string, string>>>({});
    const [fillAnswers, setFillAnswers] = useState<Record<string, Record<string, string>>>({});
    const [textAnswers, setTextAnswers] = useState<Record<string, string>>({});

    /* ─── Feedback state ─── */
    const [checkResults, setCheckResults] = useState<Record<string, CheckResult>>({});
    const [chatMessages, setChatMessages] = useState<Record<string, ChatMessage[]>>({});
    const [submitting, setSubmitting] = useState(false);
    const [submitted, setSubmitted] = useState<Set<string>>(new Set());
    const [chatInput, setChatInput] = useState<Record<string, string>>({});
    const [sendingChat, setSendingChat] = useState<Record<string, boolean>>({});
    const [chatErrors, setChatErrors] = useState<Record<string, ChatFailure | undefined>>({});

    // Sync selectedQuestions once pack is loaded
    useEffect(() => {
        if (pack?.questions) {
            setSelectedQuestions(new Set(pack.questions.map(q => q.id)));
        }
    }, [pack]);

    /* ─── Derived ─── */
    const activeQuestions = useMemo(
        () => questions.filter((q) => selectedQuestions.has(q.id)),
        [selectedQuestions, questions]
    );
    const currentQ: PracticeQuestion | undefined = activeQuestions[currentIdx];

    // 1. Loading State for Data
    if (isDataLoading) {
        return (
            <div className="page-wrapper" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
                <div className="spinner" style={{ width: 40, height: 40, borderWidth: 3 }} />
            </div>
        );
    }

    // 2. Error/Empty State
    if (!pack || questions.length === 0) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem 0' }}>
                    <h2>Contenu non disponible</h2>
                    <p>Désolé, nous n'avons pas pu charger les questions pour BAC {yearParam}.</p>
                    <Link to="/exams" className="btn btn-primary">Retour aux examens</Link>
                </div>
            </div>
        );
    }

    const meta = pack.meta;

    /* ─── Toggle question selection ─── */
    const toggleQuestion = (id: string) => {
        setSelectedQuestions((prev) => {
            const next = new Set(prev);
            if (next.has(id)) {
                if (next.size > 1) next.delete(id);
            } else {
                next.add(id);
            }
            return next;
        });
    };

    /* ─── Answer handlers ─── */
    const handleVF = (qId: string, optionId: string, value: 'V' | 'F') => {
        setVfAnswers((prev) => ({ ...prev, [qId]: { ...(prev[qId] || {}), [optionId]: value } }));
    };
    const handleFill = (qId: string, optionId: string, value: string) => {
        setFillAnswers((prev) => ({ ...prev, [qId]: { ...(prev[qId] || {}), [optionId]: value } }));
    };
    const handleText = (qId: string, value: string) => {
        setTextAnswers((prev) => ({ ...prev, [qId]: value }));
    };

    /* ─── Submit ─── */
    const handleSubmit = async () => {
        if (!currentQ) return;

        const vfA = vfAnswers[currentQ.id] || {};
        const fillA = fillAnswers[currentQ.id] || {};

        setSubmitting(true);
        try {
            /* 1. Check locally for structured questions */
            const localResult = checkLocally(currentQ, vfA, fillA);

            if (localResult) {
                /* Structured question: result is immediate, Amir message comes from the checker */
                setCheckResults((prev) => ({ ...prev, [currentQ.id]: localResult }));

                const amirMsg: ChatMessage = {
                    id: `amir-${Date.now()}`,
                    correction_id: '',
                    user_id: 'amir',
                    role: 'ASSISTANT',
                    content: localResult.amirMessage,
                    created_at: new Date().toISOString(),
                };
                setChatMessages((prev) => ({
                    ...prev,
                    [currentQ.id]: [...(prev[currentQ.id] || []), amirMsg],
                }));
            } else if (user) {
                /* Text / code question: send to RAG-backed backend */
                const answerText = buildAnswerText(currentQ, vfA, fillA, textAnswers);
                if (!answerText.trim()) { setSubmitting(false); return; }

                const fullQuestion = currentQ.codeBlock
                    ? `${currentQ.questionText}\n\nAlgorithme donné :\n${currentQ.codeBlock}`
                    : currentQ.questionText;

                const result = await submissionsApi.submit({
                    exercise_id: `practice-${meta.year}-${currentQ.id}`,
                    answer_text: `[Question: ${currentQ.questionLabel}]\n${fullQuestion}\n\n[Réponse de l'étudiant:]\n${answerText}`,
                    lang,
                });

                /* Build a single chat message from the 6-step correction */
                const c = result.correction;
                const combined = [c.step_correct, c.step_break, c.step_why_wrong, c.step_principle, c.step_solution, c.step_recap]
                    .filter(Boolean).join('\n\n');

                const amirMsg: ChatMessage = {
                    id: `amir-${Date.now()}`,
                    correction_id: c.id || '',
                    user_id: 'amir',
                    role: 'ASSISTANT',
                    content: combined || 'Voici ma correction...',
                    created_at: new Date().toISOString(),
                };
                setChatMessages((prev) => ({
                    ...prev,
                    [currentQ.id]: [...(prev[currentQ.id] || []), amirMsg],
                }));
            } else {
                /* Not logged in: still show Amir with a login prompt */
                const loginMsg: ChatMessage = {
                    id: `login-${Date.now()}`,
                    correction_id: '',
                    user_id: 'amir',
                    role: 'ASSISTANT',
                    content: '🔒 Connecte-toi pour recevoir la correction d\'Amir !',
                    created_at: new Date().toISOString(),
                };
                setChatMessages((prev) => ({
                    ...prev,
                    [currentQ.id]: [...(prev[currentQ.id] || []), loginMsg],
                }));
            }

            setSubmitted((prev) => new Set(prev).add(currentQ.id));
        } catch (err: any) {
            const errorMsg: ChatMessage = {
                id: `error-${Date.now()}`,
                correction_id: '',
                user_id: 'amir',
                role: 'ASSISTANT',
                content: `⚠️ Désolé, je n'ai pas pu analyser ta réponse. ${err.response?.data?.detail || 'Vérifie ta connexion et réessaie.'}`,
                created_at: new Date().toISOString(),
            };
            setChatMessages((prev) => ({
                ...prev,
                [currentQ.id]: [...(prev[currentQ.id] || []), errorMsg],
            }));
            setSubmitted((prev) => new Set(prev).add(currentQ.id));
        } finally {
            setSubmitting(false);
        }
    };

    /* ─── Navigation ─── */
    const goNext = () => setCurrentIdx((i) => Math.min(i + 1, activeQuestions.length - 1));
    const goPrev = () => setCurrentIdx((i) => Math.max(i - 1, 0));
    const startPractice = () => { setShowSelector(false); setCurrentIdx(0); };

    /* ─── Follow-up Chat ─── */
    const handleSendChat = async (qId: string, retryText?: string) => {
        const text = (retryText ?? chatInput[qId] ?? '').trim();
        if (!text || !currentQ) return;

        const question = currentQ;
        const isRetry = retryText !== undefined;
        const existingMessages = (chatMessages[qId] || []).slice(-10);

        const userMsg: ChatMessage = {
            id: `user-${Date.now()}`,
            correction_id: `practice-${meta.year}-${question.id}`,
            user_id: user?.id || 'guest',
            role: 'USER',
            content: text,
            created_at: new Date().toISOString(),
        };

        if (!isRetry) {
            setChatMessages(prev => ({
                ...prev,
                [qId]: [...(prev[qId] || []), userMsg],
            }));
            setChatInput(prev => ({ ...prev, [qId]: '' }));
        }
        setChatErrors(prev => ({ ...prev, [qId]: undefined }));
        setSendingChat(prev => ({ ...prev, [qId]: true }));

        try {
            const fullQuestion = question.codeBlock
                ? `${question.questionText}\n\n${question.codeBlock}`
                : question.questionText;
            const exerciseNumber = Number(
                question.exerciseLabel.match(/\d+/)?.[0]
                ?? question.id.match(/ex(\d+)/)?.[1]
                ?? 1,
            );
            const lastExistingMessage = existingMessages[existingMessages.length - 1];
            const historySource = isRetry
                && lastExistingMessage?.role === 'USER'
                && lastExistingMessage.content === text
                ? existingMessages.slice(0, -1)
                : existingMessages;

            const amirMsg = await chatApi.sendMessage(`practice-${meta.year}-${question.id}`, {
                content: text,
                history: historySource.map(message => ({
                    role: message.role,
                    content: message.content,
                })),
                practice_context: {
                    year: Number(meta.year),
                    exercise_number: exerciseNumber,
                    question_text: fullQuestion,
                    topic: question.exerciseLabel,
                    student_answer: buildAnswerText(
                        question,
                        vfAnswers[qId] || {},
                        fillAnswers[qId] || {},
                        textAnswers,
                    ),
                },
            });

            setChatMessages(prev => ({
                ...prev,
                [qId]: [...(prev[qId] || []), amirMsg],
            }));
        } catch (err: unknown) {
            console.error('Chat error:', err);
            const detail = axios.isAxiosError<{
                detail?: {
                    message?: string;
                    request_id?: string;
                    retryable?: boolean;
                };
            }>(err) ? err.response?.data?.detail : undefined;
            setChatErrors(prev => ({
                ...prev,
                [qId]: {
                    content: text,
                    message: detail?.message || "Amir est temporairement indisponible.",
                    requestId: detail?.request_id,
                    retryable: detail?.retryable ?? true,
                },
            }));
        } finally {
            setSendingChat(prev => ({ ...prev, [qId]: false }));
        }
    };

    /* ═══════════════════════════════════
       QUESTION SELECTOR VIEW
    ═══════════════════════════════════ */
    if (showSelector) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ maxWidth: 900 }}>
                    <div style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                        <Link to="/exams" style={{ color: 'var(--primary-600)', textDecoration: 'none' }}>Examens</Link>
                        <span style={{ color: 'var(--gray-400)' }}>→</span>
                        <span style={{ color: 'var(--gray-600)', fontWeight: 600 }}>BAC {meta.year} — Pratique</span>
                    </div>

                    <div className="glass-card" style={{ padding: '2rem', marginBottom: '2rem' }}>
                        <h1 style={{ fontSize: '1.75rem', fontWeight: 800, marginBottom: '0.5rem' }}>🎓 {meta.title}</h1>
                        <p style={{ color: 'var(--gray-500)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>{meta.subtitle}</p>
                        <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
                            <span className="badge badge-blue">Durée : {meta.duration}</span>
                            <span className="badge badge-yellow">Coefficient : {meta.coefficient}</span>
                            <span className="badge badge-indigo">{meta.totalPoints} points</span>
                        </div>
                    </div>

                    <h2 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '1rem' }}>📝 Choisis les questions à pratiquer</h2>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '2rem' }}>
                        {questions.map((q, idx) => {
                            const isSelected = selectedQuestions.has(q.id);
                            return (
                                <div
                                    key={q.id}
                                    onClick={() => toggleQuestion(q.id)}
                                    className="glass-card"
                                    style={{
                                        padding: '1rem 1.25rem', display: 'flex', alignItems: 'center', gap: '1rem',
                                        cursor: 'pointer',
                                        borderLeft: `4px solid ${isSelected ? 'var(--primary-500)' : 'var(--gray-200)'}`,
                                        opacity: isSelected ? 1 : 0.6, transition: 'all 0.2s ease',
                                        animation: `slide-up ${0.15 + idx * 0.04}s ease-out`,
                                    }}
                                >
                                    <div style={{
                                        width: 24, height: 24, borderRadius: 6, flexShrink: 0, transition: 'all 0.15s ease',
                                        border: `2px solid ${isSelected ? 'var(--primary-500)' : 'var(--gray-300)'}`,
                                        background: isSelected ? 'var(--primary-500)' : 'transparent',
                                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                                        fontSize: '0.75rem', color: 'white', fontWeight: 800,
                                    }}>
                                        {isSelected && '✓'}
                                    </div>
                                    <div style={{ flex: 1 }}>
                                        <div style={{ fontWeight: 700, fontSize: '0.95rem', color: 'var(--gray-800)' }}>
                                            {q.exerciseLabel} — {q.questionLabel}
                                        </div>
                                        <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.35rem', flexWrap: 'wrap' }}>
                                            <span className="badge badge-gray" style={{ fontSize: '0.7rem' }}>
                                                {q.type === 'vrai_faux' ? '✅ Vrai/Faux' : q.type === 'fill_table' ? '📊 Compléter' : q.type === 'code' ? '💻 Code' : '✍️ Texte'}
                                            </span>
                                            {q.points && <span className="badge badge-yellow" style={{ fontSize: '0.7rem' }}>{q.points} pt{q.points > 1 ? 's' : ''}</span>}
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>

                    <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
                        <button onClick={startPractice} className="btn btn-primary" style={{ minWidth: 220, fontSize: '1rem', padding: '0.75rem 2rem' }}>
                            🚀 Commencer ({selectedQuestions.size} question{selectedQuestions.size > 1 ? 's' : ''})
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    if (!currentQ) return null;

    /* ═══════════════════════════════════
       QUESTION PRACTICE VIEW
    ═══════════════════════════════════ */
    const qMessages = chatMessages[currentQ.id] || [];
    const isSubmitted = submitted.has(currentQ.id);
    const checkResult = checkResults[currentQ.id];
    const vfA = vfAnswers[currentQ.id] || {};
    const fillA = fillAnswers[currentQ.id] || {};

    /* Helper: per-option color after submit */
    const optionBorderColor = (optId: string): string => {
        if (!isSubmitted || !checkResult) return 'var(--gray-200)';
        const r = checkResult.perOption[optId];
        if (r === true) return '#22c55e';
        if (r === false) return '#ef4444';
        return 'var(--gray-200)';
    };
    const optionBg = (optId: string): string => {
        if (!isSubmitted || !checkResult) return 'var(--gray-50)';
        const r = checkResult.perOption[optId];
        if (r === true) return '#f0fdf4';
        if (r === false) return '#fef2f2';
        return 'var(--gray-50)';
    };

    /* V/F button styles — neutral during selection, correct/wrong ONLY after submit */
    const vfBtnStyle = (optId: string, value: 'V' | 'F') => {
        const selected = vfA[optId] === value;
        if (isSubmitted && checkResult) {
            const isCorrect = checkResult.perOption[optId];
            const correctValue = currentQ.correctAnswers?.[optId];
            if (value === correctValue) {
                // This is the correct button — always highlight it green after submit
                return {
                    border: '2px solid #16a34a',
                    background: '#22c55e',
                    color: 'white',
                    fontWeight: 700 as const,
                    fontSize: '0.85rem',
                    cursor: 'default' as const,
                    padding: '0.5rem 1.25rem',
                    borderRadius: 'var(--radius-md)',
                    transition: 'all 0.15s ease',
                };
            }
            if (selected && !isCorrect) {
                // Student picked this (wrong)
                return {
                    border: '2px solid #dc2626',
                    background: '#ef4444',
                    color: 'white',
                    fontWeight: 700 as const,
                    fontSize: '0.85rem',
                    cursor: 'default' as const,
                    padding: '0.5rem 1.25rem',
                    borderRadius: 'var(--radius-md)',
                    transition: 'all 0.15s ease',
                };
            }
            return {
                border: '2px solid var(--gray-200)',
                background: 'white',
                color: 'var(--gray-400)',
                fontWeight: 700 as const,
                fontSize: '0.85rem',
                cursor: 'default' as const,
                padding: '0.5rem 1.25rem',
                borderRadius: 'var(--radius-md)',
                transition: 'all 0.15s ease',
            };
        }
        // Before submit: just show selection with primary color (not green/red)
        return {
            padding: '0.5rem 1.25rem',
            borderRadius: 'var(--radius-md)',
            border: `2px solid ${selected ? 'var(--primary-500)' : 'var(--gray-300)'}`,
            background: selected ? 'var(--primary-500)' : 'white',
            color: selected ? 'white' : 'var(--gray-600)',
            fontWeight: 700 as const,
            fontSize: '0.85rem',
            cursor: 'pointer' as const,
            transition: 'all 0.15s ease',
        };
    };

    return (
        <div className="page-wrapper">
            <div className="container" style={{ maxWidth: 900 }}>

                {/* Breadcrumb + counter */}
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                        <button
                            onClick={() => setShowSelector(true)}
                            style={{ background: 'none', border: 'none', color: 'var(--primary-600)', cursor: 'pointer', fontWeight: 600, fontSize: '0.85rem', padding: 0 }}
                        >
                            ← Questions
                        </button>
                        <span style={{ color: 'var(--gray-400)' }}>→</span>
                        <span style={{ color: 'var(--gray-600)', fontWeight: 600 }}>{currentQ.questionLabel}</span>
                    </div>
                    <span style={{ fontSize: '0.8rem', color: 'var(--gray-400)', fontWeight: 600 }}>{currentIdx + 1} / {activeQuestions.length}</span>
                </div>

                {/* Progress bar */}
                <div style={{ height: 4, background: 'var(--gray-200)', borderRadius: 999, marginBottom: '1.5rem', overflow: 'hidden' }}>
                    <div style={{
                        height: '100%',
                        width: `${((currentIdx + 1) / activeQuestions.length) * 100}%`,
                        background: 'linear-gradient(90deg, var(--primary-400), var(--primary-600))',
                        borderRadius: 999, transition: 'width 0.3s ease',
                    }} />
                </div>

                {/* Exercise label */}
                <div className="glass-card" style={{ padding: '1.5rem 2rem', marginBottom: '1rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
                        <h1 style={{ fontSize: '1.35rem', fontWeight: 800 }}>{currentQ.exerciseLabel}</h1>
                        <div style={{ display: 'flex', gap: '0.5rem' }}>
                            <span className="badge badge-indigo">{currentQ.questionLabel}</span>
                            {currentQ.points && <span className="badge badge-yellow">{currentQ.points} pts</span>}
                        </div>
                    </div>
                </div>

                {/* Code block */}
                {currentQ.codeBlock && (
                    <div className="glass-card" style={{ padding: '1.25rem 1.5rem', marginBottom: '1rem' }}>
                        <pre style={{
                            background: 'var(--gray-900)', color: '#e2e8f0', padding: '1rem 1.25rem',
                            borderRadius: 'var(--radius-md)', fontSize: '0.85rem',
                            lineHeight: 1.7, overflowX: 'auto', fontFamily: "'Fira Code', 'Cascadia Code', monospace",
                            margin: 0,
                        }}>
                            {currentQ.codeBlock}
                        </pre>
                    </div>
                )}

                {/* Question text */}
                <div className="glass-card" style={{ padding: '1.5rem 2rem', marginBottom: '1.5rem' }}>
                    <h2 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--gray-500)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.75rem' }}>
                        📋 Énoncé
                    </h2>
                    <div style={{ fontSize: '0.95rem', lineHeight: 1.8, color: 'var(--gray-800)', whiteSpace: 'pre-wrap' }}>
                        {currentQ.questionText}
                    </div>
                </div>

                {/* ─── Interactive answer area ─── */}
                <div className="glass-card" style={{ padding: '1.5rem 2rem', marginBottom: '1.5rem' }}>
                    <h2 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--gray-500)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '1rem' }}>
                        ✍️ Ta Réponse
                    </h2>

                    {/* ── Vrai / Faux ── */}
                    {currentQ.type === 'vrai_faux' && currentQ.options && (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                            {currentQ.options.map((opt) => (
                                <div key={opt.id} style={{
                                    padding: '1rem 1.25rem', borderRadius: 'var(--radius-md)',
                                    border: `1.5px solid ${optionBorderColor(opt.id)}`,
                                    background: optionBg(opt.id),
                                    transition: 'all 0.2s ease',
                                }}>
                                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', flexWrap: 'wrap' }}>
                                        <div style={{ flex: 1 }}>
                                            <span style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--gray-800)' }}>{opt.label}</span>
                                            {opt.contentHtml && (
                                                <pre style={{
                                                    marginTop: '0.5rem', background: 'var(--gray-900)', color: '#e2e8f0',
                                                    padding: '0.75rem 1rem', borderRadius: 'var(--radius-sm)', fontSize: '0.8rem',
                                                    lineHeight: 1.6, fontFamily: "'Fira Code', monospace", overflowX: 'auto',
                                                }}>
                                                    {opt.contentHtml}
                                                </pre>
                                            )}
                                        </div>
                                        <div style={{ display: 'flex', gap: '0.5rem', flexShrink: 0 }}>
                                            <button
                                                onClick={() => !isSubmitted && handleVF(currentQ.id, opt.id, 'V')}
                                                style={vfBtnStyle(opt.id, 'V')}
                                            >
                                                ✓ Vrai
                                            </button>
                                            <button
                                                onClick={() => !isSubmitted && handleVF(currentQ.id, opt.id, 'F')}
                                                style={vfBtnStyle(opt.id, 'F')}
                                            >
                                                ✗ Faux
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}

                    {/* ── Fill Table ── */}
                    {currentQ.type === 'fill_table' && currentQ.options && (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                            {currentQ.options.map((opt) => {
                                const val = fillA[opt.id] || '';
                                const borderColor = isSubmitted && checkResult
                                    ? checkResult.perOption[opt.id] === true ? '#22c55e' : checkResult.perOption[opt.id] === false ? '#ef4444' : 'var(--gray-200)'
                                    : 'var(--gray-200)';
                                return (
                                    <div key={opt.id} style={{
                                        display: 'flex', alignItems: 'center', gap: '1rem',
                                        padding: '0.75rem 1rem', borderRadius: 'var(--radius-md)',
                                        border: `1.5px solid ${borderColor}`, background: 'var(--gray-50)', transition: 'border-color 0.2s ease',
                                    }}>
                                        <span style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--gray-700)', flex: 1 }}>
                                            {opt.label.replace(' → nb = ?', '')}
                                        </span>
                                        <span style={{ color: 'var(--gray-400)', fontWeight: 600, fontSize: '0.85rem' }}>nb =</span>
                                        <input
                                            type="text"
                                            value={val}
                                            onChange={(e) => !isSubmitted && handleFill(currentQ.id, opt.id, e.target.value)}
                                            readOnly={isSubmitted}
                                            className="input-field"
                                            style={{ width: 80, textAlign: 'center', fontWeight: 700, fontSize: '1rem' }}
                                            placeholder="?"
                                        />
                                        {/* Show correct value if wrong */}
                                        {isSubmitted && checkResult && checkResult.perOption[opt.id] === false && (
                                            <span style={{ fontSize: '0.8rem', color: '#22c55e', fontWeight: 700 }}>
                                                ✓ {currentQ.correctAnswers?.[opt.id]}
                                            </span>
                                        )}
                                    </div>
                                );
                            })}
                        </div>
                    )}

                    {/* ── Text / Code ── */}
                    {(currentQ.type === 'text' || currentQ.type === 'code') && (
                        <textarea
                            value={textAnswers[currentQ.id] || ''}
                            onChange={(e) => handleText(currentQ.id, e.target.value)}
                            placeholder={currentQ.type === 'code' ? 'Écris ton algorithme ici...' : 'Écris ta réponse ici...'}
                            className="input-field"
                            style={{
                                minHeight: currentQ.type === 'code' ? 250 : 150,
                                resize: 'vertical',
                                fontFamily: currentQ.type === 'code' ? "'Fira Code', 'Cascadia Code', monospace" : 'inherit',
                                fontSize: '0.9rem', lineHeight: 1.7,
                            }}
                        />
                    )}

                    {/* Submit button */}
                    <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1rem', gap: '0.75rem' }}>
                        {isSubmitted && (
                            <button
                                onClick={() => {
                                    setSubmitted(prev => { const n = new Set(prev); n.delete(currentQ.id); return n; });
                                    setCheckResults(prev => { const n = { ...prev }; delete n[currentQ.id]; return n; });
                                    setChatMessages(prev => { const n = { ...prev }; delete n[currentQ.id]; return n; });
                                    if (currentQ.type === 'vrai_faux') setVfAnswers(prev => { const n = { ...prev }; delete n[currentQ.id]; return n; });
                                    if (currentQ.type === 'fill_table') setFillAnswers(prev => { const n = { ...prev }; delete n[currentQ.id]; return n; });
                                    if (currentQ.type === 'text' || currentQ.type === 'code') setTextAnswers(prev => { const n = { ...prev }; delete n[currentQ.id]; return n; });
                                }}
                                className="btn btn-secondary"
                            >
                                🔄 Réessayer
                            </button>
                        )}
                        <button
                            onClick={handleSubmit}
                            disabled={submitting || isSubmitted}
                            className="btn btn-primary"
                            style={{ minWidth: 180, opacity: isSubmitted ? 0.5 : 1 }}
                        >
                            {submitting ? (
                                <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <span className="spinner" /> Amir réfléchit...
                                </span>
                            ) : isSubmitted ? '✅ Répondu' : '🚀 Soumettre à Amir'}
                        </button>
                    </div>
                </div>

                {/* ─── Amir Chat Response (Interactive) ─── */}
                {qMessages.length > 0 && (
                    <div className="glass-card" style={{ padding: '1.5rem 2rem', marginBottom: '1.5rem', animation: 'slide-up 0.4s ease-out' }}>
                        <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            🤖 Amir
                        </h3>

                        {/* Message History */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
                            {qMessages.map((msg) => {
                                const isAmir = msg.role === 'ASSISTANT';
                                return (
                                    <div
                                        key={msg.id}
                                        style={{
                                            alignSelf: isAmir ? 'flex-start' : 'flex-end',
                                            maxWidth: '85%',
                                            padding: '1rem 1.25rem',
                                            borderRadius: isAmir ? '0 1.5rem 1.5rem 1.5rem' : '1.5rem 1.5rem 0 1.5rem',
                                            background: isAmir
                                                ? (checkResult?.isFullyCorrect && qMessages.length === 1 ? '#f0fdf4' : 'var(--gray-100)')
                                                : 'var(--primary-600)',
                                            color: isAmir ? 'var(--gray-800)' : 'white',
                                            borderLeft: isAmir ? `4px solid ${checkResult?.isFullyCorrect ? '#22c55e' : 'var(--primary-400)'}` : 'none',
                                            fontSize: '0.9rem',
                                            lineHeight: 1.6,
                                            whiteSpace: 'pre-wrap',
                                            boxShadow: isAmir ? 'none' : '0 4px 12px rgba(37, 99, 235, 0.2)',
                                        }}
                                    >
                                        {msg.content}
                                    </div>
                                );
                            })}

                            {sendingChat[currentQ.id] && (
                                <div style={{ alignSelf: 'flex-start', padding: '0.75rem 1.25rem', background: 'var(--gray-50)', borderRadius: '0 1rem 1rem 1rem', fontSize: '0.85rem' }}>
                                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <span className="spinner" style={{ width: 14, height: 14 }} /> Amir répond...
                                    </span>
                                </div>
                            )}

                            {chatErrors[currentQ.id] && (
                                <div
                                    role="alert"
                                    style={{
                                        alignSelf: 'stretch',
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'space-between',
                                        gap: '1rem',
                                        padding: '0.85rem 1rem',
                                        borderRadius: '0.85rem',
                                        border: '1px solid #fecaca',
                                        background: '#fef2f2',
                                        color: '#991b1b',
                                        fontSize: '0.85rem',
                                    }}
                                >
                                    <span>
                                        {chatErrors[currentQ.id]?.message}
                                        {chatErrors[currentQ.id]?.requestId
                                            ? ` (réf. ${chatErrors[currentQ.id]?.requestId})`
                                            : ''}
                                    </span>
                                    {chatErrors[currentQ.id]?.retryable && (
                                        <button
                                            type="button"
                                            onClick={() => handleSendChat(
                                                currentQ.id,
                                                chatErrors[currentQ.id]?.content,
                                            )}
                                            disabled={sendingChat[currentQ.id]}
                                            className="btn btn-secondary"
                                            style={{ flexShrink: 0, padding: '0.4rem 0.75rem' }}
                                        >
                                            Réessayer
                                        </button>
                                    )}
                                </div>
                            )}
                        </div>

                        {/* Follow-up Input */}
                        <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1rem', borderTop: '1px solid var(--gray-100)', paddingTop: '1.25rem' }}>
                            <input
                                type="text"
                                value={chatInput[currentQ.id] || ''}
                                onChange={(e) => setChatInput(prev => ({ ...prev, [currentQ.id]: e.target.value }))}
                                onKeyDown={(e) => e.key === 'Enter' && handleSendChat(currentQ.id)}
                                placeholder="Pose une question à Amir..."
                                className="input-field"
                                style={{ borderRadius: '999px', padding: '0.6rem 1.25rem' }}
                            />
                            <button
                                onClick={() => handleSendChat(currentQ.id)}
                                disabled={sendingChat[currentQ.id] || !(chatInput[currentQ.id] || '').trim()}
                                className="btn btn-primary"
                                style={{ borderRadius: '999px', padding: '0 1.5rem', minWidth: 'auto', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
                            >
                                <span style={{ fontSize: '1.2rem', transform: 'translateY(-1px)' }}>↗</span>
                            </button>
                        </div>
                    </div>
                )}

                {/* ─── Navigation ─── */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '3rem', gap: '1rem' }}>
                    <button onClick={goPrev} disabled={currentIdx === 0} className="btn btn-secondary" style={{ minWidth: 140, opacity: currentIdx === 0 ? 0.4 : 1 }}>
                        ← Précédent
                    </button>

                    {/* Question dots */}
                    <div style={{ display: 'flex', gap: '0.375rem', flexWrap: 'wrap', justifyContent: 'center' }}>
                        {activeQuestions.map((q, i) => {
                            const cr = checkResults[q.id];
                            const isDone = submitted.has(q.id);
                            const dotColor = i === currentIdx
                                ? 'var(--primary-500)'
                                : isDone
                                    ? (cr?.isFullyCorrect ? '#22c55e' : '#ef4444')
                                    : 'var(--gray-300)';
                            return (
                                <button
                                    key={q.id}
                                    onClick={() => setCurrentIdx(i)}
                                    title={q.questionLabel}
                                    style={{
                                        width: 10, height: 10, borderRadius: '50%', border: 'none',
                                        cursor: 'pointer', transition: 'all 0.15s ease',
                                        background: dotColor,
                                        transform: i === currentIdx ? 'scale(1.3)' : 'scale(1)',
                                    }}
                                />
                            );
                        })}
                    </div>

                    <button onClick={goNext} disabled={currentIdx === activeQuestions.length - 1} className="btn btn-primary" style={{ minWidth: 140, opacity: currentIdx === activeQuestions.length - 1 ? 0.4 : 1 }}>
                        Suivant →
                    </button>
                </div>
            </div>
        </div>
    );
}
