import { useState, useEffect } from 'react';
import { useAuthStore } from '../../store/authStore';
import { examsApi } from '../../api/exams';
import { exercisesApi } from '../../api/exercises';
import type { Exam } from '../../types';

export function AdminDashboard() {
    const { user } = useAuthStore();
    const [exams, setExams] = useState<Exam[]>([]);
    const [loading, setLoading] = useState(true);

    // Exam form
    const [showExamForm, setShowExamForm] = useState(false);
    const [examYear, setExamYear] = useState(2024);
    const [examSession, setExamSession] = useState('PRINCIPALE');
    const [examSection, setExamSection] = useState('SCIENCES DE L\'INFORMATIQUE');
    const [examDesc, setExamDesc] = useState('');
    const [saving, setSaving] = useState(false);

    // Exercise form
    const [showExForm, setShowExForm] = useState(false);
    const [selectedExamId, setSelectedExamId] = useState('');
    const [exNumber, setExNumber] = useState(1);
    const [exTitle, setExTitle] = useState('');
    const [exTopic, setExTopic] = useState('Algorithmique');
    const [exQuestion, setExQuestion] = useState('');
    const [exPoints, setExPoints] = useState(4);
    const [exCorrection, setExCorrection] = useState('');
    const [exKeyConcepts, setExKeyConcepts] = useState('');

    const loadExams = () => {
        setLoading(true);
        examsApi.list().then(d => setExams(d.exams)).finally(() => setLoading(false));
    };

    useEffect(() => { loadExams(); }, []);

    const handleCreateExam = async (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);
        try {
            await examsApi.create({ 
                year: examYear, 
                session: examSession, 
                section: examSection,
                description: examDesc || undefined 
            });
            setShowExamForm(false);
            setExamYear(2024);
            setExamDesc('');
            loadExams();
        } finally {
            setSaving(false);
        }
    };

    const handleCreateExercise = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!selectedExamId) return;
        setSaving(true);
        try {
            const ex = await exercisesApi.create({
                exam_id: selectedExamId,
                exercise_number: exNumber,
                title: exTitle || undefined,
                topic: exTopic,
                question_text: exQuestion,
                max_points: exPoints,
            });

            // Add official correction if provided
            if (exCorrection.trim()) {
                const concepts = exKeyConcepts ? exKeyConcepts.split(',').map(s => s.trim()).filter(Boolean) : undefined;
                await fetch(`${import.meta.env.VITE_API_BASE_URL}/exercises/${ex.id}/correction`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
                    },
                    body: JSON.stringify({ content: exCorrection, key_concepts: concepts }),
                });
            }

            setShowExForm(false);
            setExQuestion('');
            setExCorrection('');
            setExTitle('');
            setExKeyConcepts('');
            loadExams();
        } finally {
            setSaving(false);
        }
    };

    if (user?.role !== 'ADMIN') {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem' }}>
                    <h2>🔒 Accès réservé aux administrateurs</h2>
                </div>
            </div>
        );
    }

    return (
        <div className="page-wrapper">
            <div className="container">
                <h1 style={{ fontSize: '1.75rem', fontWeight: 800, marginBottom: '2rem' }}>
                    ⚙️ Administration
                </h1>

                {/* Action Buttons */}
                <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '2rem', flexWrap: 'wrap' }}>
                    <button onClick={() => setShowExamForm(!showExamForm)} className="btn btn-primary">
                        + Nouvel Examen
                    </button>
                    <button onClick={() => setShowExForm(!showExForm)} className="btn btn-secondary">
                        + Nouvel Exercice
                    </button>
                </div>

                {/* Exam Form */}
                {showExamForm && (
                    <div className="glass-card animate-slide-up" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
                        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>Créer un Examen</h3>
                        <form onSubmit={handleCreateExam} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                                <select className="input-field" style={{ width: 120 }} value={examYear}
                                    onChange={e => setExamYear(parseInt(e.target.value))}>
                                    {Array.from({ length: 17 }, (_, i) => 2025 - i).map(y => (
                                        <option key={y} value={y}>{y}</option>
                                    ))}
                                </select>
                                <select className="input-field" style={{ width: 180 }} value={examSession}
                                    onChange={e => setExamSession(e.target.value)}>
                                    <option value="PRINCIPALE">Principale</option>
                                    <option value="CONTROLE">Contrôle</option>
                                </select>
                                <select className="input-field" style={{ minWidth: 200 }} value={examSection}
                                    onChange={e => setExamSection(e.target.value)}>
                                    <option value="SCIENCES DE L'INFORMATIQUE">Informatique</option>
                                    <option value="MATHEMATIQUES">Mathématiques</option>
                                    <option value="SCIENCES EXPERIMENTALES">Sciences Exp</option>
                                    <option value="TECHNIQUE">Technique</option>
                                    <option value="ECONOMIE ET GESTION">Économie</option>
                                    <option value="LETTRES">Lettres</option>
                                    <option value="SPORT">Sport</option>
                                </select>
                            </div>
                            <input className="input-field" placeholder="Description (optionnel)" value={examDesc}
                                onChange={e => setExamDesc(e.target.value)} />
                            <button type="submit" className="btn btn-primary" disabled={saving} style={{ alignSelf: 'flex-start' }}>
                                {saving ? 'Création...' : 'Créer l\'examen'}
                            </button>
                        </form>
                    </div>
                )}

                {/* Exercise Form */}
                {showExForm && (
                    <div className="glass-card animate-slide-up" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
                        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>Créer un Exercice + Correction</h3>
                        <form onSubmit={handleCreateExercise} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                                <select className="input-field" style={{ flex: 1, minWidth: 200 }} value={selectedExamId}
                                    onChange={e => setSelectedExamId(e.target.value)} required>
                                    <option value="">Sélectionner un examen</option>
                                    {exams.map(ex => (
                                        <option key={ex.id} value={ex.id}>{ex.year} — {ex.session}</option>
                                    ))}
                                </select>
                                <input type="number" className="input-field" style={{ width: 80 }} value={exNumber}
                                    onChange={e => setExNumber(parseInt(e.target.value))} min={1} placeholder="N°" />
                                <input type="number" className="input-field" style={{ width: 100 }} value={exPoints}
                                    onChange={e => setExPoints(parseFloat(e.target.value))} step={0.5} placeholder="Points" />
                            </div>
                            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                                <input className="input-field" style={{ flex: 1 }} placeholder="Titre (optionnel)"
                                    value={exTitle} onChange={e => setExTitle(e.target.value)} />
                                <select className="input-field" style={{ width: 200 }} value={exTopic}
                                    onChange={e => setExTopic(e.target.value)}>
                                    {['Algorithmique', 'Récursivité', 'Base de données', 'Programmation orientée objet',
                                        'Structures de données', 'Complexité', 'Réseaux', 'Programmation Web'
                                    ].map(t => <option key={t} value={t}>{t}</option>)}
                                </select>
                            </div>
                            <textarea className="input-field" placeholder="Énoncé de l'exercice *" required rows={6}
                                value={exQuestion} onChange={e => setExQuestion(e.target.value)}
                                style={{ fontFamily: 'monospace', fontSize: '0.85rem' }} />
                            <textarea className="input-field" placeholder="Correction officielle (optionnel)" rows={6}
                                value={exCorrection} onChange={e => setExCorrection(e.target.value)}
                                style={{ fontFamily: 'monospace', fontSize: '0.85rem' }} />
                            <input className="input-field" placeholder="Concepts clés (séparés par virgules)"
                                value={exKeyConcepts} onChange={e => setExKeyConcepts(e.target.value)} />
                            <button type="submit" className="btn btn-primary" disabled={saving} style={{ alignSelf: 'flex-start' }}>
                                {saving ? 'Création...' : 'Créer l\'exercice'}
                            </button>
                        </form>
                    </div>
                )}

                {/* Exam Table */}
                <div className="glass-card" style={{ overflow: 'auto' }}>
                    {loading ? (
                        <div style={{ textAlign: 'center', padding: '3rem' }}>
                            <div className="spinner" style={{ margin: '0 auto' }} />
                        </div>
                    ) : (
                        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
                            <thead>
                                <tr style={{ borderBottom: '2px solid var(--gray-200)' }}>
                                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left', fontWeight: 700, color: 'var(--gray-600)' }}>Année</th>
                                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left', fontWeight: 700, color: 'var(--gray-600)' }}>Session</th>
                                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left', fontWeight: 700, color: 'var(--gray-600)' }}>Section</th>
                                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left', fontWeight: 700, color: 'var(--gray-600)' }}>Exercices</th>
                                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left', fontWeight: 700, color: 'var(--gray-600)' }}>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {exams.map(exam => (
                                    <tr key={exam.id} style={{ borderBottom: '1px solid var(--gray-100)' }}>
                                        <td style={{ padding: '0.75rem 1rem', fontWeight: 700 }}>{exam.year}</td>
                                        <td style={{ padding: '0.75rem 1rem' }}>
                                            <span className={`badge ${exam.session === 'PRINCIPALE' ? 'badge-blue' : 'badge-orange'}`}>
                                                {exam.session === 'PRINCIPALE' ? 'Principale' : 'Contrôle'}
                                            </span>
                                        </td>
                                        <td style={{ padding: '0.75rem 1rem' }}>
                                            <span className="badge badge-gray" style={{ fontSize: '0.7rem' }}>
                                                {exam.section || '---'}
                                            </span>
                                        </td>
                                        <td style={{ padding: '0.75rem 1rem' }}>{exam.exercise_count || 0}</td>
                                        <td style={{ padding: '0.75rem 1rem' }}>
                                            <button
                                                onClick={() => { if (confirm('Supprimer cet examen ?')) examsApi.delete(exam.id).then(loadExams); }}
                                                className="btn btn-ghost"
                                                style={{ fontSize: '0.8rem', color: 'var(--error-500)' }}
                                            >
                                                🗑️ Supprimer
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </div>
            </div>
        </div>
    );
}
