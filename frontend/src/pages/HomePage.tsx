import { Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

interface FeatureCard {
    icon: string;
    title: string;
    desc: string;
    color: string;
    to: string | null;
}

const FEATURES: FeatureCard[] = [
    {
        icon: '🧠',
        title: 'Correction IA structurée',
        desc: 'Chaque réponse est analysée en 6 étapes pédagogiques — de ce que tu as bien fait à la solution complète.',
        color: 'var(--primary-100)',
        to: null,
    },
    {
        icon: '💬',
        title: 'Chat de suivi',
        desc: "Pose des questions sur ta correction. L'IA réexplique avec des exemples adaptés, comme un vrai professeur.",
        color: 'var(--success-100)',
        to: null,
    },
    {
        icon: '📊',
        title: 'Banque de questions',
        desc: "15 ans d'examens BAC Informatique — filtrés par année, sujet et session.",
        color: 'var(--warning-100)',
        to: '/exams',
    },
    {
        icon: '🇹🇳',
        title: 'Mode Darija (bêta)',
        desc: 'Reçois tes corrections en Darija tunisienne pour mieux comprendre les concepts.',
        color: '#fce7f3',
        to: null,
    },
    {
        icon: '🧩',
        title: 'Analyse des lacunes',
        desc: 'Visualise les concepts que tu rates le plus souvent — avec un classement personnalisé pour cibler tes révisions.',
        color: 'var(--primary-50)',
        to: '/concept-gaps',
    },
];

function FeatureCardItem({ feature }: { feature: FeatureCard }) {
    const inner = (
        <div
            className="glass-card"
            style={{
                padding: '2rem',
                cursor: feature.to ? 'pointer' : 'default',
                transition: 'transform 0.2s ease, box-shadow 0.2s ease',
                textDecoration: 'none',
                display: 'block',
            }}
            onMouseEnter={feature.to ? (e) => {
                (e.currentTarget as HTMLDivElement).style.transform = 'translateY(-3px)';
                (e.currentTarget as HTMLDivElement).style.boxShadow = 'var(--shadow-lg)';
            } : undefined}
            onMouseLeave={feature.to ? (e) => {
                (e.currentTarget as HTMLDivElement).style.transform = '';
                (e.currentTarget as HTMLDivElement).style.boxShadow = '';
            } : undefined}
        >
            <div style={{
                width: 56,
                height: 56,
                borderRadius: 'var(--radius-lg)',
                background: feature.color,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '1.5rem',
                marginBottom: '1rem',
            }}>
                {feature.icon}
            </div>
            <h3 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.5rem' }}>
                {feature.title}
                {feature.to && (
                    <span style={{ marginLeft: '0.4rem', fontSize: '0.75rem', color: 'var(--primary-500)', fontWeight: 600 }}>
                        →
                    </span>
                )}
            </h3>
            <p style={{ fontSize: '0.875rem', color: 'var(--gray-500)', lineHeight: 1.6 }}>
                {feature.desc}
            </p>
        </div>
    );

    if (feature.to) {
        return (
            <Link to={feature.to} style={{ textDecoration: 'none' }}>
                {inner}
            </Link>
        );
    }
    return inner;
}

export function HomePage() {
    const { user } = useAuthStore();

    return (
        <div className="page-wrapper">
            <div className="container">
                {/* Hero Section */}
                <section style={{
                    textAlign: 'center',
                    padding: '4rem 0 3rem',
                    animation: 'slide-up 0.6s ease-out',
                }}>
                    <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🎓</div>
                    <h1 style={{
                        fontSize: 'clamp(2rem, 5vw, 3.5rem)',
                        fontWeight: 900,
                        background: 'linear-gradient(135deg, var(--primary-700), var(--primary-500), #7c3aed)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        marginBottom: '1rem',
                        lineHeight: 1.1,
                    }}>
                        TuniBAC AI
                    </h1>
                    <p style={{
                        fontSize: '1.25rem',
                        color: 'var(--gray-600)',
                        maxWidth: 600,
                        margin: '0 auto 2rem',
                        lineHeight: 1.6,
                    }}>
                        Le tuteur intelligent pour le Baccalauréat Tunisien —
                        <br />
                        <strong style={{ color: 'var(--primary-700)' }}>Sciences de l'Informatique</strong>
                    </p>
                    <p style={{
                        fontSize: '1rem',
                        color: 'var(--gray-500)',
                        maxWidth: 500,
                        margin: '0 auto 2.5rem',
                    }}>
                        Pratique les exercices du BAC, reçois des corrections IA structurées
                        et comprends tes erreurs — 24h/24, 7j/7
                    </p>
                    <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                        <Link to="/exams" className="btn btn-primary" style={{ fontSize: '1rem', padding: '0.875rem 2rem' }}>
                            📚 Explorer les examens
                        </Link>
                        {!user && (
                            <Link to="/auth/register" className="btn btn-secondary" style={{ fontSize: '1rem', padding: '0.875rem 2rem' }}>
                                Créer un compte gratuit
                            </Link>
                        )}
                    </div>
                </section>

                {/* Features Grid */}
                <section style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                    gap: '1.5rem',
                    padding: '2rem 0 4rem',
                }}>
                    {FEATURES.map((feature) => (
                        <FeatureCardItem key={feature.title} feature={feature} />
                    ))}
                </section>
            </div>
        </div>
    );
}
