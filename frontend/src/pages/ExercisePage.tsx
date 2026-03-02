import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { exercisesApi } from '../api/exercises';
import { submissionsApi } from '../api/submissions';
import { chatApi } from '../api/chat';
import { useExerciseStore } from '../store/exerciseStore';
import { useAuthStore } from '../store/authStore';
import type { Exercise, AiCorrection, ChatMessage } from '../types';

const STEP_CONFIG = [
    { key: 'step_correct', label: 'Ce que vous avez bien fait', color: '#22c55e', bg: '#f0fdf4', icon: '✅' },
    { key: 'step_break', label: 'Où le raisonnement casse', color: '#f97316', bg: '#fff7ed', icon: '⚠️' },
    { key: 'step_why_wrong', label: "Pourquoi c'est incorrect", color: '#ef4444', bg: '#fef2f2', icon: '❌' },
    { key: 'step_principle', label: 'Le principe correct', color: '#3b82f6', bg: '#eff6ff', icon: '📘' },
    { key: 'step_solution', label: 'Solution complète', color: '#6366f1', bg: '#eef2ff', icon: '💡' },
    { key: 'step_recap', label: 'Récapitulatif', color: '#7c3aed', bg: '#f5f3ff', icon: '📝' },
] as const;

const CHAT_SUGGESTIONS = [
    "Je ne comprends pas l'étape 3",
    'Explique différemment',
    'Donne moi un exemple',
    'Quel est le concept clé ?',
];

export function ExercisePage() {
    const { exerciseId } = useParams<{ exerciseId: string }>();
    const { user } = useAuthStore();
    const { lang, setLang } = useExerciseStore();

    const [exercise, setExercise] = useState<Exercise | null>(null);
    const [loading, setLoading] = useState(true);

    // Answer submission
    const [answerText, setAnswerText] = useState('');
    const [submitting, setSubmitting] = useState(false);
    const [correction, setCorrection] = useState<AiCorrection | null>(null);
    const [submitError, setSubmitError] = useState('');

    // Chat
    const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
    const [chatInput, setChatInput] = useState('');
    const [chatLoading, setChatLoading] = useState(false);

    useEffect(() => {
        if (!exerciseId) return;
        exercisesApi.get(exerciseId)
            .then(setExercise)
            .catch(console.error)
            .finally(() => setLoading(false));
    }, [exerciseId]);

    const handleSubmit = async () => {
        if (!answerText.trim() || !exerciseId || !user) return;
        setSubmitting(true);
        setSubmitError('');
        try {
            const result = await submissionsApi.submit({
                exercise_id: exerciseId,
                answer_text: answerText,
                lang,
            });
            setCorrection(result.correction);
        } catch (err: any) {
            setSubmitError(err.response?.data?.detail || 'Erreur lors de la soumission');
        } finally {
            setSubmitting(false);
        }
    };

    const sendChatMessage = async (content: string) => {
        if (!correction || !content.trim()) return;
        setChatLoading(true);

        // Optimistic user message
        const tempUserMsg: ChatMessage = {
            id: 'temp-user',
            correction_id: correction.id,
            user_id: user?.id || '',
            role: 'USER',
            content,
            created_at: new Date().toISOString(),
        };
        setChatMessages((prev) => [...prev, tempUserMsg]);
        setChatInput('');

        try {
            const assistantMsg = await chatApi.sendMessage(correction.id, content);
            setChatMessages((prev) => [
                ...prev.filter((m) => m.id !== 'temp-user'),
                { ...tempUserMsg, id: `user-${Date.now()}` },
                assistantMsg,
            ]);
        } catch {
            setChatMessages((prev) => prev.filter((m) => m.id !== 'temp-user'));
        } finally {
            setChatLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem 0' }}>
                    <div className="spinner" style={{ width: 40, height: 40, margin: '0 auto 1rem', borderWidth: 3 }} />
                    <p style={{ color: 'var(--gray-500)' }}>Chargement de l'exercice...</p>
                </div>
            </div>
        );
    }

    if (!exercise) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem 0' }}>
                    <h2>Exercice non trouvé</h2>
                    <Link to="/exams" className="btn btn-primary" style={{ marginTop: '1rem' }}>Retour</Link>
                </div>
            </div>
        );
    }

    return (
        <div className="page-wrapper">
            <div className="container" style={{ maxWidth: 900 }}>
                {/* Breadcrumb */}
                <div style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                    <Link to="/exams" style={{ color: 'var(--primary-600)', textDecoration: 'none' }}>Examens</Link>
                    <span style={{ color: 'var(--gray-400)' }}>→</span>
                    {exercise.exams && (
                        <>
                            <Link to={`/exams/${exercise.exam_id}`} style={{ color: 'var(--primary-600)', textDecoration: 'none' }}>
                                {exercise.exams.year}
                            </Link>
                            <span style={{ color: 'var(--gray-400)' }}>→</span>
                        </>
                    )}
                    <span style={{ color: 'var(--gray-600)', fontWeight: 600 }}>
                        Exercice {exercise.exercise_number}
                    </span>
                </div>

                {/* Exercise Header */}
                <div className="glass-card" style={{ padding: '1.5rem 2rem', marginBottom: '1.5rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
                        <h1 style={{ fontSize: '1.5rem', fontWeight: 800 }}>
                            {exercise.title || `Exercice ${exercise.exercise_number}`}
                        </h1>
                        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                            <span className="badge badge-indigo">{exercise.topic}</span>
                            <span className="badge badge-yellow">{exercise.max_points} pts</span>
                        </div>
                    </div>
                </div>

                {/* Question */}
                <div className="glass-card" style={{ padding: '2rem', marginBottom: '1.5rem' }}>
                    <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--gray-600)', marginBottom: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                        📋 Énoncé
                    </h2>
                    <div style={{ fontSize: '0.95rem', lineHeight: 1.8, color: 'var(--gray-800)', whiteSpace: 'pre-wrap' }}>
                        {exercise.question_text}
                    </div>
                    {exercise.question_image_url && (
                        <img
                            src={exercise.question_image_url}
                            alt="Diagramme"
                            style={{ maxWidth: '100%', marginTop: '1rem', borderRadius: 'var(--radius-md)' }}
                        />
                    )}
                </div>

                {/* Answer Panel */}
                {!correction && (
                    <div className="glass-card" style={{ padding: '2rem', marginBottom: '1.5rem', animation: 'slide-up 0.3s ease-out' }}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
                            <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--gray-600)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                                ✍️ Ta Réponse
                            </h2>
                            {/* Lang Toggle */}
                            <div style={{ display: 'flex', gap: '0.25rem', background: 'var(--gray-100)', borderRadius: 'var(--radius-md)', padding: '0.25rem' }}>
                                {(['FR', 'DZ'] as const).map((l) => (
                                    <button
                                        key={l}
                                        onClick={() => setLang(l)}
                                        style={{
                                            padding: '0.375rem 0.75rem',
                                            fontSize: '0.8rem',
                                            fontWeight: 600,
                                            borderRadius: 'var(--radius-sm)',
                                            border: 'none',
                                            cursor: 'pointer',
                                            background: lang === l ? 'white' : 'transparent',
                                            color: lang === l ? 'var(--primary-700)' : 'var(--gray-500)',
                                            boxShadow: lang === l ? 'var(--shadow-sm)' : 'none',
                                        }}
                                    >
                                        {l === 'FR' ? '🇫🇷 Français' : '🇹🇳 Darija β'}
                                    </button>
                                ))}
                            </div>
                        </div>

                        <textarea
                            value={answerText}
                            onChange={(e) => setAnswerText(e.target.value)}
                            placeholder="Écris ta réponse ici..."
                            className="input-field"
                            style={{
                                minHeight: 200,
                                resize: 'vertical',
                                fontFamily: "'Fira Code', 'Cascadia Code', monospace",
                                fontSize: '0.9rem',
                                lineHeight: 1.7,
                            }}
                        />

                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '1rem' }}>
                            <span style={{ fontSize: '0.8rem', color: 'var(--gray-400)' }}>
                                {answerText.length} caractères
                            </span>

                            {submitError && (
                                <span style={{ fontSize: '0.85rem', color: 'var(--error-600)' }}>
                                    {submitError}
                                </span>
                            )}

                            <button
                                onClick={handleSubmit}
                                disabled={!answerText.trim() || submitting || !user}
                                className="btn btn-primary"
                                style={{ minWidth: 160 }}
                            >
                                {submitting ? (
                                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <span className="spinner" /> Correction en cours...
                                    </span>
                                ) : !user ? (
                                    'Connecte-toi d\'abord'
                                ) : (
                                    '🚀 Soumettre ma réponse'
                                )}
                            </button>
                        </div>
                    </div>
                )}

                {/* Correction Panel */}
                {correction && (
                    <div style={{ animation: 'slide-up 0.5s ease-out' }}>
                        {/* Score */}
                        {correction.score_estimate != null && (
                            <div className="glass-card" style={{ padding: '1.25rem 2rem', marginBottom: '1rem', textAlign: 'center' }}>
                                <span style={{ fontSize: '0.85rem', color: 'var(--gray-500)' }}>Score estimé</span>
                                <div style={{
                                    fontSize: '2.5rem',
                                    fontWeight: 900,
                                    background: `linear-gradient(135deg, ${correction.score_estimate >= exercise.max_points * 0.5 ? '#22c55e' : '#ef4444'}, ${correction.score_estimate >= exercise.max_points * 0.5 ? '#16a34a' : '#dc2626'})`,
                                    WebkitBackgroundClip: 'text',
                                    WebkitTextFillColor: 'transparent',
                                }}>
                                    {correction.score_estimate} / {exercise.max_points}
                                </div>
                            </div>
                        )}

                        {/* 6-Step Correction */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '1.5rem' }}>
                            {STEP_CONFIG.map(({ key, label, color, bg, icon }, idx) => (
                                <div
                                    key={key}
                                    className="glass-card"
                                    style={{
                                        padding: '1.25rem 1.5rem',
                                        borderLeft: `4px solid ${color}`,
                                        animation: `slide-up ${0.3 + idx * 0.08}s ease-out`,
                                    }}
                                >
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                                        <span style={{
                                            width: 28,
                                            height: 28,
                                            borderRadius: '50%',
                                            background: bg,
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            fontSize: '0.8rem',
                                        }}>
                                            {icon}
                                        </span>
                                        <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color }}>
                                            Étape {idx + 1} — {label}
                                        </h3>
                                    </div>
                                    <p style={{ fontSize: '0.9rem', lineHeight: 1.7, color: 'var(--gray-700)', whiteSpace: 'pre-wrap' }}>
                                        {(correction as any)[key]}
                                    </p>
                                </div>
                            ))}
                        </div>

                        {/* Detected Errors */}
                        {correction.detected_errors && correction.detected_errors.length > 0 && (
                            <div style={{ marginBottom: '1rem', display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                                <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--gray-600)', marginRight: '0.25rem' }}>
                                    Erreurs détectées:
                                </span>
                                {correction.detected_errors.map((err, i) => (
                                    <span key={i} className="badge badge-red">
                                        {err.type}: {err.description}
                                    </span>
                                ))}
                            </div>
                        )}

                        {/* Missing Concepts */}
                        {correction.missing_concepts && correction.missing_concepts.length > 0 && (
                            <div style={{ marginBottom: '1.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                                <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--gray-600)', marginRight: '0.25rem' }}>
                                    Concepts manquants:
                                </span>
                                {correction.missing_concepts.map((c, i) => (
                                    <span key={i} className="badge badge-yellow">{c}</span>
                                ))}
                            </div>
                        )}

                        {/* Follow-Up Chat */}
                        <div className="glass-card" style={{ padding: '1.5rem 2rem' }}>
                            <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>
                                💬 Questions sur la correction
                            </h3>

                            {/* Chat Messages */}
                            {chatMessages.length > 0 && (
                                <div style={{ maxHeight: 320, overflowY: 'auto', marginBottom: '1rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                    {chatMessages.map((msg) => (
                                        <div
                                            key={msg.id}
                                            style={{
                                                display: 'flex',
                                                justifyContent: msg.role === 'USER' ? 'flex-end' : 'flex-start',
                                            }}
                                        >
                                            <div style={{
                                                maxWidth: '80%',
                                                padding: '0.75rem 1rem',
                                                borderRadius: 'var(--radius-lg)',
                                                background: msg.role === 'USER'
                                                    ? 'linear-gradient(135deg, var(--primary-500), var(--primary-600))'
                                                    : 'var(--gray-100)',
                                                color: msg.role === 'USER' ? 'white' : 'var(--gray-800)',
                                                fontSize: '0.875rem',
                                                lineHeight: 1.6,
                                                whiteSpace: 'pre-wrap',
                                            }}>
                                                {msg.content}
                                            </div>
                                        </div>
                                    ))}
                                    {chatLoading && (
                                        <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
                                            <div style={{
                                                padding: '0.75rem 1rem',
                                                borderRadius: 'var(--radius-lg)',
                                                background: 'var(--gray-100)',
                                                display: 'flex',
                                                alignItems: 'center',
                                                gap: '0.5rem',
                                            }}>
                                                <span className="spinner" />
                                                <span style={{ fontSize: '0.85rem', color: 'var(--gray-500)' }}>Réflexion...</span>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            )}

                            {/* Quick Suggestions */}
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.75rem' }}>
                                {CHAT_SUGGESTIONS.map((s) => (
                                    <button
                                        key={s}
                                        onClick={() => sendChatMessage(s)}
                                        disabled={chatLoading}
                                        style={{
                                            padding: '0.375rem 0.75rem',
                                            fontSize: '0.8rem',
                                            border: '1.5px solid var(--gray-200)',
                                            borderRadius: '9999px',
                                            background: 'white',
                                            cursor: 'pointer',
                                            color: 'var(--gray-600)',
                                            transition: 'all 0.15s ease',
                                        }}
                                        onMouseEnter={(e) => { e.currentTarget.style.borderColor = 'var(--primary-300)'; e.currentTarget.style.color = 'var(--primary-700)'; }}
                                        onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'var(--gray-200)'; e.currentTarget.style.color = 'var(--gray-600)'; }}
                                    >
                                        {s}
                                    </button>
                                ))}
                            </div>

                            {/* Chat Input */}
                            <div style={{ display: 'flex', gap: '0.5rem' }}>
                                <input
                                    value={chatInput}
                                    onChange={(e) => setChatInput(e.target.value)}
                                    onKeyDown={(e) => e.key === 'Enter' && sendChatMessage(chatInput)}
                                    placeholder="Pose ta question ici..."
                                    className="input-field"
                                    style={{ flex: 1 }}
                                />
                                <button
                                    onClick={() => sendChatMessage(chatInput)}
                                    disabled={!chatInput.trim() || chatLoading}
                                    className="btn btn-primary"
                                >
                                    Envoyer
                                </button>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
