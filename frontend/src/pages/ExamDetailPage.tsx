import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { examsApi } from '../api/exams';
import type { Exam, Exercise } from '../types';

export function ExamDetailPage() {
    const { examId } = useParams<{ examId: string }>();
    const [exam, setExam] = useState<Exam | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!examId) return;
        examsApi.get(examId)
            .then(setExam)
            .catch(console.error)
            .finally(() => setLoading(false));
    }, [examId]);

    if (loading) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem 0' }}>
                    <div className="spinner" style={{ width: 40, height: 40, margin: '0 auto 1rem', borderWidth: 3 }} />
                    <p style={{ color: 'var(--gray-500)' }}>Chargement de l'examen...</p>
                </div>
            </div>
        );
    }

    if (!exam) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem 0' }}>
                    <h2>Examen non trouvé</h2>
                    <Link to="/exams" className="btn btn-primary" style={{ marginTop: '1rem' }}>
                        Retour aux examens
                    </Link>
                </div>
            </div>
        );
    }

    const exercises: Exercise[] = exam.exercises || [];

    return (
        <div className="page-wrapper">
            <div className="container">
                {/* Breadcrumb */}
                <div style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                    <Link to="/exams" style={{ color: 'var(--primary-600)', textDecoration: 'none' }}>Examens</Link>
                    <span style={{ color: 'var(--gray-400)' }}>→</span>
                    <span style={{ color: 'var(--gray-600)', fontWeight: 600 }}>{exam.year} — {exam.section} — {exam.session === 'PRINCIPALE' ? 'Principale' : 'Contrôle'}</span>
                </div>

                {/* Exam Header */}
                <div className="glass-card" style={{ padding: '2rem', marginBottom: '2rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
                        <div>
                            <h1 style={{ fontSize: '1.75rem', fontWeight: 800 }}>
                                BAC {exam.year} <span style={{ color: 'var(--gray-400)', fontWeight: 400 }}>|</span> {exam.section}
                            </h1>
                            <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.5rem', flexWrap: 'wrap' }}>
                                <span className={`badge ${exam.session === 'PRINCIPALE' ? 'badge-blue' : 'badge-orange'}`}>
                                    {exam.session === 'PRINCIPALE' ? 'Session Principale' : 'Session Contrôle'}
                                </span>
                                <span className="badge badge-gray">{exercises.length} exercice{exercises.length > 1 ? 's' : ''}</span>
                            </div>
                        </div>
                        {exam.pdf_url && (
                            <a href={exam.pdf_url} target="_blank" rel="noreferrer" className="btn btn-secondary">
                                📄 Télécharger PDF
                            </a>
                        )}
                    </div>
                    {exam.description && (
                        <p style={{ fontSize: '0.9rem', color: 'var(--gray-500)', marginTop: '1rem', lineHeight: 1.6 }}>
                            {exam.description}
                        </p>
                    )}
                </div>

                {/* Exercise List */}
                <h2 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '1rem' }}>
                    Exercices
                </h2>

                {exercises.length === 0 ? (
                    <div className="glass-card" style={{ padding: '3rem', textAlign: 'center' }}>
                        <div style={{ fontSize: '2.5rem', marginBottom: '0.75rem' }}>📝</div>
                        <p style={{ color: 'var(--gray-500)' }}>Aucun exercice ajouté pour cet examen.</p>
                    </div>
                ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                        {exercises.map((ex, idx) => (
                            <Link
                                key={ex.id}
                                to={`/exercises/${ex.id}`}
                                style={{ textDecoration: 'none' }}
                            >
                                <div
                                    className="glass-card"
                                    style={{
                                        padding: '1.25rem 1.5rem',
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'space-between',
                                        cursor: 'pointer',
                                        animation: `slide-up ${0.2 + idx * 0.06}s ease-out`,
                                    }}
                                >
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                                        <div style={{
                                            width: 42,
                                            height: 42,
                                            borderRadius: 'var(--radius-lg)',
                                            background: 'linear-gradient(135deg, var(--primary-100), var(--primary-200))',
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            fontSize: '1rem',
                                            fontWeight: 800,
                                            color: 'var(--primary-700)',
                                        }}>
                                            {ex.exercise_number}
                                        </div>
                                        <div>
                                            <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--gray-800)', marginBottom: '0.25rem' }}>
                                                {ex.title || `Exercice ${ex.exercise_number}`}
                                            </h3>
                                            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                                                <span className="badge badge-indigo">{ex.topic}</span>
                                                <span className="badge badge-yellow">{ex.max_points} pts</span>
                                            </div>
                                        </div>
                                    </div>
                                    <span style={{ fontSize: '0.85rem', color: 'var(--primary-600)', fontWeight: 600 }}>
                                        Résoudre →
                                    </span>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
