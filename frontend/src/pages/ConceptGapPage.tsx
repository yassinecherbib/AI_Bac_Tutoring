import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { fetchConceptGaps, ConceptGap } from '../api/analytics';
import { useAuthStore } from '../store/authStore';
import { Icon, type IconName } from '../components/ui/Icon';

type CategoryFilter = 'all' | 'missing' | 'prerequisite';

function SkeletonBar() {
    return <div className="concept-skeleton" />;
}

function ConceptBar({ gap, maxCount }: { gap: ConceptGap; maxCount: number }) {
    const isMissing = gap.category === 'missing';
    const percentage = maxCount > 0 ? (gap.count / maxCount) * 100 : 0;

    const badgeText = isMissing ? 'Manquant' : 'Prérequis';

    return (
        <div className="concept-row">
            <div className="concept-label">
                <span>{gap.concept}</span>
                <span className={`badge ${isMissing ? 'badge-red' : 'badge-orange'}`}>{badgeText}</span>
            </div>
            <div className="chart-bar-track" aria-hidden="true">
                <div className={`chart-bar-fill ${isMissing ? 'is-missing' : 'is-prerequisite'}`} style={{ width: `${percentage}%` }} />
            </div>
            <span className="concept-count">×{gap.count}</span>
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
                    <Icon name="shield" size={28} />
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
                <div style={{ marginBottom: '2rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
                        <h1 style={{
                            fontSize: 'clamp(1.5rem, 4vw, 2.25rem)',
                            fontWeight: 700,
                            color: 'var(--text-primary)',
                            margin: 0,
                        }}>
                            Analyse des lacunes
                        </h1>
                    </div>
                    <p style={{ color: 'var(--gray-500)', fontSize: '0.95rem', margin: 0 }}>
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
                        { label: 'Soumissions', value: isLoading ? '—' : data?.total_submissions ?? 0, icon: 'book' as IconName },
                        { label: 'Corrections IA', value: isLoading ? '—' : data?.total_corrections ?? 0, icon: 'check' as IconName },
                        { label: 'Lacunes manquantes', value: isLoading ? '—' : missingCount, icon: 'alert' as IconName },
                        { label: 'Prérequis faibles', value: isLoading ? '—' : prereqCount, icon: 'chart' as IconName },
                    ].map(card => (
                        <div key={card.label} className="glass-card concept-stat">
                            <Icon name={card.icon} size={20} />
                            <div className="concept-stat-value">
                                {card.value}
                            </div>
                            <div className="concept-stat-label">
                                {card.label}
                            </div>
                        </div>
                    ))}
                </div>

                {/* Filter Tabs */}
                <div className="concept-filters">
                    {([
                        { key: 'all', label: 'Tous' },
                        { key: 'missing', label: 'Manquants' },
                        { key: 'prerequisite', label: 'Prérequis' },
                    ] as { key: CategoryFilter; label: string }[]).map(tab => (
                        <button
                            key={tab.key}
                            onClick={() => setFilter(tab.key)}
                            style={{
                                padding: '0.5rem 1.1rem',
                                borderRadius: 'var(--radius-md)',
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
                            <Icon name="alert" size={24} />
                            <p>Impossible de charger les données. Réessaie plus tard.</p>
                        </div>
                    )}

                    {/* Empty state */}
                    {!isLoading && !isError && filteredGaps.length === 0 && (
                        <div style={{ textAlign: 'center', padding: '3rem 0' }}>
                            <Icon name={data?.total_submissions === 0 ? 'book' : 'check'} size={28} />
                            <h3 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.5rem', color: 'var(--gray-700)' }}>
                                {data?.total_submissions === 0
                                    ? 'Aucune soumission encore'
                                    : 'Aucune lacune dans cette catégorie !'}
                            </h3>
                            <p style={{ color: 'var(--gray-500)', fontSize: '0.875rem', marginBottom: '1.5rem' }}>
                                {data?.total_submissions === 0
                                    ? 'Soumets tes premières réponses pour que l\'IA identifie tes lacunes.'
                                    : 'Continue comme ça !'}
                            </p>
                            {data?.total_submissions === 0 && (
                                <Link to="/exams" className="btn btn-primary" style={{ textDecoration: 'none' }}>
                                    Voir les examens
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
                            <div style={{ width: 12, height: 12, borderRadius: 2, background: 'var(--error-fill)' }} />
                            Concept non maîtrisé
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                            <div style={{ width: 12, height: 12, borderRadius: 2, background: 'var(--warning-500)' }} />
                            Prérequis à renforcer
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
