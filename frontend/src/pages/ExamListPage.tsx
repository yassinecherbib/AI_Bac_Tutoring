import { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { examsApi } from '../api/exams';
import type { Exam } from '../types';

const YEARS = Array.from({ length: 16 }, (_, i) => 2009 + i).reverse();

const SECTION_LABELS: Record<string, string> = {
    'SI': 'Sciences de l\'informatique',
    'MATH': 'Mathématiques',
    'SC_EXP': 'Sciences Expérimentales',
    'TECH': 'Technique',
    'ECO_GEST': 'Économie et Gestion',
    'LETTRES': 'Lettres',
    'SPORT': 'Sport',
};

const SECTION_COLORS: Record<string, string> = {
    'SI': 'badge-indigo',
    'MATH': 'badge-blue',
    'SC_EXP': 'badge-green',
    'TECH': 'badge-orange',
    'ECO_GEST': 'badge-yellow',
    'LETTRES': 'badge-purple',
    'SPORT': 'badge-red',
};

export function ExamListPage() {
    const [params, setParams] = useSearchParams();
    const [exams, setExams] = useState<Exam[]>([]);
    const [loading, setLoading] = useState(true);

    const yearFilter = params.get('year');
    const sessionFilter = params.get('session');
    const sectionFilter = params.get('section');

    useEffect(() => {
        setLoading(true);
        const queryParams: Record<string, any> = {};
        if (yearFilter) queryParams.year = parseInt(yearFilter);
        if (sessionFilter) queryParams.session = sessionFilter;
        if (sectionFilter) queryParams.section = sectionFilter;

        examsApi.list(queryParams)
            .then((data) => setExams(data.exams))
            .catch(console.error)
            .finally(() => setLoading(false));
    }, [yearFilter, sessionFilter, sectionFilter]);

    const setFilter = (key: string, val: string) => {
        const next = new URLSearchParams(params);
        val ? next.set(key, val) : next.delete(key);
        setParams(next);
    };

    return (
        <div className="page-wrapper">
            <div className="container">
                {/* Header */}
                <div style={{ marginBottom: '2rem' }}>
                    <h1 style={{ fontSize: '2rem', fontWeight: 800, marginBottom: '0.5rem' }}>
                        📚 Examens BAC Informatique
                    </h1>
                    {yearFilter ? (
                        <p style={{
                            fontSize: '1.35rem',
                            fontWeight: 800,
                            color: 'var(--primary-700)',
                            letterSpacing: '-0.02em',
                            marginBottom: '0.35rem',
                        }}>
                            BAC {yearFilter}
                        </p>
                    ) : null}
                    <p style={{ color: 'var(--gray-500)', fontSize: '1rem' }}>
                        {yearFilter
                            ? `Examens pour l'année ${yearFilter} — filtre par session ci-dessous`
                            : "15 ans d'examens — Filtre par année et session"}
                    </p>
                </div>

                {/* Interactive Practice Banners */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem' }}>
                    <Link to="/practice/2019" style={{ textDecoration: 'none' }}>
                        <div
                            className="glass-card"
                            style={{
                                padding: '1.5rem 2rem',
                                background: 'linear-gradient(135deg, var(--primary-50), var(--primary-100))',
                                borderLeft: '4px solid var(--primary-500)',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'space-between',
                                gap: '1rem',
                                flexWrap: 'wrap',
                                animation: 'slide-up 0.3s ease-out',
                            }}
                        >
                            <div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--primary-800)', marginBottom: '0.25rem' }}>
                                    🎓 Mode Pratique Interactif — BAC 2019
                                </div>
                                <div style={{ fontSize: '0.85rem', color: 'var(--primary-600)' }}>
                                    Questions V/F, complétion de tableaux, rédaction — avec correction instantanée par Amir
                                </div>
                            </div>
                            <span className="btn btn-primary" style={{ flexShrink: 0 }}>
                                Pratiquer →
                            </span>
                        </div>
                    </Link>
                    <Link to="/practice/2018" style={{ textDecoration: 'none' }}>
                        <div
                            className="glass-card"
                            style={{
                                padding: '1.5rem 2rem',
                                background: 'linear-gradient(135deg, var(--primary-50), var(--primary-100))',
                                borderLeft: '4px solid var(--primary-500)',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'space-between',
                                gap: '1rem',
                                flexWrap: 'wrap',
                                animation: 'slide-up 0.3s ease-out',
                            }}
                        >
                            <div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--primary-800)', marginBottom: '0.25rem' }}>
                                    🎓 Mode Pratique Interactif — BAC 2018
                                </div>
                                <div style={{ fontSize: '0.85rem', color: 'var(--primary-600)' }}>
                                    Questions V/F, complétion de tableaux, rédaction — avec correction instantanée par Amir
                                </div>
                            </div>
                            <span className="btn btn-primary" style={{ flexShrink: 0 }}>
                                Pratiquer →
                            </span>
                        </div>
                    </Link>
                    <Link to="/practice/2017" style={{ textDecoration: 'none' }}>
                        <div
                            className="glass-card"
                            style={{
                                padding: '1.5rem 2rem',
                                background: 'linear-gradient(135deg, var(--primary-50), var(--primary-100))',
                                borderLeft: '4px solid var(--primary-500)',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'space-between',
                                gap: '1rem',
                                flexWrap: 'wrap',
                                animation: 'slide-up 0.3s ease-out',
                            }}
                        >
                            <div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--primary-800)', marginBottom: '0.25rem' }}>
                                    🎓 Mode Pratique Interactif — BAC 2017
                                </div>
                                <div style={{ fontSize: '0.85rem', color: 'var(--primary-600)' }}>
                                    Questions V/F, complétion de tableaux, rédaction — avec correction instantanée par Amir
                                </div>
                            </div>
                            <span className="btn btn-primary" style={{ flexShrink: 0 }}>
                                Pratiquer →
                            </span>
                        </div>
                    </Link>
                    <Link to="/practice/2016" style={{ textDecoration: 'none' }}>
                        <div
                            className="glass-card"
                            style={{
                                padding: '1.5rem 2rem',
                                background: 'linear-gradient(135deg, var(--primary-50), var(--primary-100))',
                                borderLeft: '4px solid var(--primary-500)',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'space-between',
                                gap: '1rem',
                                flexWrap: 'wrap',
                                animation: 'slide-up 0.3s ease-out',
                            }}
                        >
                            <div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--primary-800)', marginBottom: '0.25rem' }}>
                                    🎓 Mode Pratique Interactif — BAC 2016
                                </div>
                                <div style={{ fontSize: '0.85rem', color: 'var(--primary-600)' }}>
                                    Questions V/F, complétion de tableaux, rédaction — avec correction instantanée par Amir
                                </div>
                            </div>
                            <span className="btn btn-primary" style={{ flexShrink: 0 }}>
                                Pratiquer →
                            </span>
                        </div>
                    </Link>
                    <Link to="/practice/2015" style={{ textDecoration: 'none' }}>
                        <div
                            className="glass-card"
                            style={{
                                padding: '1.5rem 2rem',
                                background: 'linear-gradient(135deg, var(--primary-50), var(--primary-100))',
                                borderLeft: '4px solid var(--primary-500)',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'space-between',
                                gap: '1rem',
                                flexWrap: 'wrap',
                                animation: 'slide-up 0.3s ease-out',
                            }}
                        >
                            <div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--primary-800)', marginBottom: '0.25rem' }}>
                                    🎓 Mode Pratique Interactif — BAC 2015
                                </div>
                                <div style={{ fontSize: '0.85rem', color: 'var(--primary-600)' }}>
                                    Questions V/F, complétion de tableaux, rédaction — avec correction instantanée par Amir
                                </div>
                            </div>
                            <span className="btn btn-primary" style={{ flexShrink: 0 }}>
                                Pratiquer →
                            </span>
                        </div>
                    </Link>
                </div>

                {/* Filter Bar */}
                <div style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: '0.75rem',
                    marginBottom: '2rem',
                    animation: 'slide-up 0.3s ease-out',
                }}>
                    <select
                        value={yearFilter || ''}
                        onChange={(e) => setFilter('year', e.target.value)}
                        className="input-field"
                        style={{ width: 'auto', minWidth: 180 }}
                    >
                        <option value="">Toutes les années</option>
                        {YEARS.map((y) => (
                            <option key={y} value={y}>BAC {y}</option>
                        ))}
                    </select>

                    <select
                        value={sessionFilter || ''}
                        onChange={(e) => setFilter('session', e.target.value)}
                        className="input-field"
                        style={{ width: 'auto', minWidth: 180 }}
                    >
                        <option value="">Toutes les sessions</option>
                        <option value="PRINCIPALE">Principale</option>
                        <option value="CONTROLE">Contrôle</option>
                    </select>

                    <select
                        value={sectionFilter || ''}
                        onChange={(e) => setFilter('section', e.target.value)}
                        className="input-field"
                        style={{ width: 'auto', minWidth: 200 }}
                    >
                        <option value="">Toutes les sections</option>
                        {Object.entries(SECTION_LABELS).map(([code, label]) => (
                            <option key={code} value={code}>{label}</option>
                        ))}
                    </select>

                    {(yearFilter || sessionFilter || sectionFilter) && (
                        <button
                            onClick={() => setParams({})}
                            className="btn btn-ghost"
                            style={{ fontSize: '0.85rem' }}
                        >
                            ✕ Réinitialiser
                        </button>
                    )}
                </div>

                {/* Exam Grid */}
                {loading ? (
                    <div style={{ textAlign: 'center', padding: '4rem 0' }}>
                        <div className="spinner" style={{ width: 40, height: 40, margin: '0 auto 1rem', borderWidth: 3 }} />
                        <p style={{ color: 'var(--gray-500)' }}>Chargement des examens...</p>
                    </div>
                ) : exams.length === 0 ? (
                    <div className="glass-card" style={{
                        textAlign: 'center',
                        padding: '4rem 2rem',
                    }}>
                        <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🔍</div>
                        <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
                            Aucun examen trouvé
                        </h3>
                        <p style={{ color: 'var(--gray-500)', fontSize: '0.9rem' }}>
                            Essaye avec des filtres différents ou contacte un admin pour ajouter des examens.
                        </p>
                    </div>
                ) : (
                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
                        gap: '1.25rem',
                    }}>
                        {exams.map((exam, idx) => (
                            <Link
                                key={exam.id}
                                to={`/exams/${exam.id}`}
                                style={{ textDecoration: 'none' }}
                            >
                                <div
                                    className="glass-card"
                                    style={{
                                        padding: '1.5rem',
                                        cursor: 'pointer',
                                        animation: `slide-up ${0.3 + idx * 0.05}s ease-out`,
                                    }}
                                >
                                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
                                        <span style={{
                                            fontSize: '1.75rem',
                                            fontWeight: 900,
                                            background: 'linear-gradient(135deg, var(--primary-600), var(--primary-800))',
                                            WebkitBackgroundClip: 'text',
                                            WebkitTextFillColor: 'transparent',
                                        }}>
                                            BAC {exam.year}
                                        </span>
                                        <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap', justifyContent: 'flex-end' }}>
                                            <span className={`badge ${SECTION_COLORS[exam.section] || 'badge-gray'}`} style={{ whiteSpace: 'nowrap' }}>
                                                {SECTION_LABELS[exam.section] || exam.section}
                                            </span>
                                            <span className={`badge ${exam.session === 'PRINCIPALE' ? 'badge-blue' : 'badge-orange'}`}>
                                                {exam.session === 'PRINCIPALE' ? 'Principale' : 'Contrôle'}
                                            </span>
                                        </div>
                                    </div>

                                    {exam.description && (
                                        <p style={{ fontSize: '0.85rem', color: 'var(--gray-500)', marginBottom: '1rem', lineHeight: 1.5 }}>
                                            {exam.description}
                                        </p>
                                    )}

                                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                                        <span className="badge badge-gray">
                                            {exam.exercise_count || 0} exercice{(exam.exercise_count || 0) > 1 ? 's' : ''}
                                        </span>
                                        <span style={{ fontSize: '0.8rem', color: 'var(--primary-600)', fontWeight: 600 }}>
                                            Voir →
                                        </span>
                                    </div>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
