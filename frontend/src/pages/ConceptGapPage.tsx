import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { fetchConceptGaps, ConceptGap } from '../api/analytics';
import { useAuthStore } from '../store/authStore';

type CategoryFilter = 'all' | 'missing' | 'prerequisite';

function SkeletonBar() {
    return (
        <div style={{
            height: 48,
            borderRadius: 'var(--radius-md)',
            background: 'linear-gradient(90deg, var(--gray-100) 25%, var(--gray-200) 50%, var(--gray-100) 75%)',
            backgroundSize: '200% 100%',
            animation: 'shimmer 1.5s infinite',
            marginBottom: '0.75rem',
        }} />
    );
}

function ConceptBar({ gap, maxCount }: { gap: ConceptGap; maxCount: number }) {
    const isMissing = gap.category === 'missing';
    const percentage = maxCount > 0 ? (gap.count / maxCount) * 100 : 0;

    const barColor = isMissing
        ? 'linear-gradient(90deg, #ef4444, #f87171)'
        : 'linear-gradient(90deg, #f59e0b, #fbbf24)';

    const badgeBg = isMissing ? '#fef2f2' : '#fffbeb';
    const badgeColor = isMissing ? '#dc2626' : '#d97706';
    const badgeText = isMissing ? 'Manquant' : 'Prérequis';

    return (
        <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '1rem',
            padding: '0.75rem 1rem',
            borderRadius: 'var(--radius-md)',
            background: 'var(--gray-50)',
            border: '1px solid var(--gray-100)',
            transition: 'transform 0.15s ease, box-shadow 0.15s ease',
        }}
            onMouseEnter={e => {
                (e.currentTarget as HTMLDivElement).style.transform = 'translateX(4px)';
                (e.currentTarget as HTMLDivElement).style.boxShadow = 'var(--shadow-md)';
            }}
            onMouseLeave={e => {
                (e.currentTarget as HTMLDivElement).style.transform = '';
                (e.currentTarget as HTMLDivElement).style.boxShadow = '';
            }}
        >
            {/* Concept name + category badge */}
            <div style={{ flex: '0 0 220px', display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--gray-800)' }}>
                    {gap.concept}
                </span>
                <span style={{
                    fontSize: '0.7rem',
                    fontWeight: 700,
                    padding: '0.15rem 0.5rem',
                    borderRadius: 9999,
                    background: badgeBg,
                    color: badgeColor,
                    letterSpacing: '0.03em',
                }}>
                    {badgeText}
                </span>
            </div>

            {/* Progress bar */}
            <div style={{ flex: 1, height: 10, background: 'var(--gray-200)', borderRadius: 9999, overflow: 'hidden' }}>
                <div style={{
                    width: `${percentage}%`,
                    height: '100%',
                    background: barColor,
                    borderRadius: 9999,
                    transition: 'width 0.6s cubic-bezier(0.4,0,0.2,1)',
                }} />
            </div>

            {/* Count badge */}
            <div style={{
                flex: '0 0 40px',
                textAlign: 'right',
                fontSize: '0.875rem',
                fontWeight: 700,
                color: isMissing ? '#dc2626' : '#d97706',
            }}>
                ×{gap.count}
            </div>
        </div>
    );
}

export function ConceptGapPage() {
    const { user } = useAuthStore();
    const [filter, setFilter] = useState<CategoryFilter>('all');

    const { data, isLoading, isError } = useQuery({
        queryKey: ['concept-gaps'],
        queryFn: fetchConceptGaps,
        enabled: !!user,
    });

    const filteredGaps: ConceptGap[] = (data?.gaps ?? []).filter((g) =>
        filter === 'all' ? true : g.category === filter
    );

    const maxCount = filteredGaps.length > 0 ? filteredGaps[0].count : 1;

    // Counts per category
    const missingCount = data?.gaps.filter(g => g.category === 'missing').length ?? 0;
    const prereqCount = data?.gaps.filter(g => g.category === 'prerequisite').length ?? 0;

    if (!user) {
        return (
            <div className="page-wrapper">
                <div className="container" style={{ textAlign: 'center', padding: '4rem 0' }}>
                    <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🔒</div>
                    <h2 style={{ marginBottom: '0.5rem' }}>Connexion requise</h2>
                    <p style={{ color: 'var(--gray-500)', marginBottom: '1.5rem' }}>
                        Connecte-toi pour voir l'analyse de tes lacunes conceptuelles.
                    </p>
                    <Link to="/auth/login" className="btn btn-primary">Se connecter</Link>
                </div>
            </div>
        );
    }

    return (
        <div className="page-wrapper">
            <div className="container" style={{ maxWidth: 860, padding: '2rem 1rem' }}>

                {/* Page Header */}
                <div style={{ marginBottom: '2rem', animation: 'slide-up 0.5s ease-out' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
                        <span style={{ fontSize: '2rem' }}>🧩</span>
                        <h1 style={{
                            fontSize: 'clamp(1.5rem, 4vw, 2.25rem)',
                            fontWeight: 900,
                            background: 'linear-gradient(135deg, var(--primary-700), #7c3aed)',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                            margin: 0,
                        }}>
                            Analyse des lacunes
                        </h1>
                    </div>
                    <p style={{ color: 'var(--gray-500)', fontSize: '0.95rem', margin: 0, paddingLeft: '2.75rem' }}>
                        Concepts identifiés comme manquants ou à renforcer dans tes corrections IA.
                    </p>
                </div>

                {/* Summary Cards */}
                <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
                    gap: '1rem',
                    marginBottom: '2rem',
                }}>
                    {[
                        { label: 'Soumissions', value: isLoading ? '—' : data?.total_submissions ?? 0, icon: '📝', color: 'var(--primary-100)' },
                        { label: 'Corrections IA', value: isLoading ? '—' : data?.total_corrections ?? 0, icon: '🤖', color: 'var(--success-100)' },
                        { label: 'Lacunes manquantes', value: isLoading ? '—' : missingCount, icon: '🔴', color: '#fef2f2' },
                        { label: 'Prérequis faibles', value: isLoading ? '—' : prereqCount, icon: '🟡', color: '#fffbeb' },
                    ].map(card => (
                        <div key={card.label} className="glass-card" style={{ padding: '1.25rem', textAlign: 'center' }}>
                            <div style={{
                                width: 44,
                                height: 44,
                                borderRadius: 'var(--radius-lg)',
                                background: card.color,
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                fontSize: '1.25rem',
                                margin: '0 auto 0.75rem',
                            }}>
                                {card.icon}
                            </div>
                            <div style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--gray-800)' }}>
                                {card.value}
                            </div>
                            <div style={{ fontSize: '0.75rem', color: 'var(--gray-500)', marginTop: '0.25rem' }}>
                                {card.label}
                            </div>
                        </div>
                    ))}
                </div>

                {/* Filter Tabs */}
                <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem' }}>
                    {([
                        { key: 'all', label: 'Tous' },
                        { key: 'missing', label: '🔴 Manquants' },
                        { key: 'prerequisite', label: '🟡 Prérequis' },
                    ] as { key: CategoryFilter; label: string }[]).map(tab => (
                        <button
                            key={tab.key}
                            onClick={() => setFilter(tab.key)}
                            style={{
                                padding: '0.5rem 1.1rem',
                                borderRadius: 9999,
                                border: filter === tab.key
                                    ? '2px solid var(--primary-500)'
                                    : '2px solid var(--gray-200)',
                                background: filter === tab.key ? 'var(--primary-50)' : 'transparent',
                                color: filter === tab.key ? 'var(--primary-700)' : 'var(--gray-500)',
                                fontWeight: filter === tab.key ? 700 : 500,
                                fontSize: '0.85rem',
                                cursor: 'pointer',
                                transition: 'all 0.2s ease',
                            }}
                        >
                            {tab.label}
                        </button>
                    ))}
                </div>

                {/* Main Content */}
                <div className="glass-card" style={{ padding: '1.5rem' }}>

                    {/* Loading */}
                    {isLoading && (
                        <div>
                            {Array.from({ length: 8 }).map((_, i) => <SkeletonBar key={i} />)}
                        </div>
                    )}

                    {/* Error */}
                    {isError && (
                        <div style={{ textAlign: 'center', padding: '3rem 0', color: 'var(--error-600)' }}>
                            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>⚠️</div>
                            <p>Impossible de charger les données. Réessaie plus tard.</p>
                        </div>
                    )}

                    {/* Empty state */}
                    {!isLoading && !isError && filteredGaps.length === 0 && (
                        <div style={{ textAlign: 'center', padding: '3rem 0' }}>
                            <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>
                                {data?.total_submissions === 0 ? '📭' : '✅'}
                            </div>
                            <h3 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.5rem', color: 'var(--gray-700)' }}>
                                {data?.total_submissions === 0
                                    ? 'Aucune soumission encore'
                                    : 'Aucune lacune dans cette catégorie !'}
                            </h3>
                            <p style={{ color: 'var(--gray-500)', fontSize: '0.875rem', marginBottom: '1.5rem' }}>
                                {data?.total_submissions === 0
                                    ? 'Soumets tes premières réponses pour que l\'IA identifie tes lacunes.'
                                    : 'Continue comme ça ! 💪'}
                            </p>
                            {data?.total_submissions === 0 && (
                                <Link to="/exams" className="btn btn-primary" style={{ textDecoration: 'none' }}>
                                    📚 Voir les examens
                                </Link>
                            )}
                        </div>
                    )}

                    {/* Gap bars */}
                    {!isLoading && !isError && filteredGaps.length > 0 && (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                            <div style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                padding: '0 1rem',
                                marginBottom: '0.5rem',
                                fontSize: '0.75rem',
                                fontWeight: 600,
                                color: 'var(--gray-400)',
                                letterSpacing: '0.04em',
                                textTransform: 'uppercase',
                            }}>
                                <span>Concept</span>
                                <span style={{ marginLeft: 'auto' }}>Occurrences</span>
                            </div>
                            {filteredGaps.map((gap) => (
                                <ConceptBar key={`${gap.concept}-${gap.category}`} gap={gap} maxCount={maxCount} />
                            ))}
                        </div>
                    )}
                </div>

                {/* Legend */}
                {!isLoading && filteredGaps.length > 0 && (
                    <div style={{
                        display: 'flex',
                        gap: '1.5rem',
                        justifyContent: 'center',
                        marginTop: '1.25rem',
                        fontSize: '0.8rem',
                        color: 'var(--gray-500)',
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                            <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#ef4444' }} />
                            Concept non maîtrisé
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                            <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#f59e0b' }} />
                            Prérequis à renforcer
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
