import { Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { Icon, type IconName } from '../components/ui/Icon';

interface Feature {
    icon: IconName;
    title: string;
    desc: string;
    to: string | null;
}

const FEATURES: Feature[] = [
    {
        icon: 'check',
        title: 'Correction IA structurée',
        desc: 'Chaque réponse est analysée en 6 étapes pédagogiques — de ce que tu as bien fait à la solution complète.',
        to: null,
    },
    {
        icon: 'message',
        title: 'Chat de suivi',
        desc: "Pose des questions sur ta correction. L'IA réexplique avec des exemples adaptés, comme un vrai professeur.",
        to: null,
    },
    {
        icon: 'book',
        title: 'Banque de questions',
        desc: "15 ans d'examens BAC Informatique — filtrés par année, sujet et session.",
        to: '/exams',
    },
    {
        icon: 'message',
        title: 'Mode Darija (bêta)',
        desc: 'Reçois tes corrections en Darija tunisienne pour mieux comprendre les concepts.',
        to: null,
    },
    {
        icon: 'chart',
        title: 'Analyse des lacunes',
        desc: 'Visualise les concepts que tu rates le plus souvent — avec un classement personnalisé pour cibler tes révisions.',
        to: '/concept-gaps',
    },
];

function FeatureItem({ feature }: { feature: Feature }) {
    const contents = (
        <>
            <h3 className="home-feature-title"><Icon name={feature.icon} size={19} /> {feature.title}{feature.to && <Icon name="arrow" size={16} />}</h3>
            <p>{feature.desc}</p>
        </>
    );

    return feature.to
        ? <Link to={feature.to} className="home-feature home-feature-link">{contents}</Link>
        : <div className="home-feature">{contents}</div>;
}

export function HomePage() {
    const { user } = useAuthStore();

    return (
        <div className="page-wrapper">
            <div className="container">
                <section className="home-hero">
                    <span className="home-eyebrow">Révision · BAC Informatique</span>
                    <h1>TuniBAC AI</h1>
                    <p className="home-lede">
                        Le tuteur intelligent pour le Baccalauréat Tunisien — <strong>Sciences de l'Informatique</strong>
                    </p>
                    <p className="home-copy">
                        Pratique les exercices du BAC, reçois des corrections IA structurées
                        et comprends tes erreurs — 24h/24, 7j/7
                    </p>
                    <div className="home-actions">
                        <Link to="/exams" className="btn btn-primary">Explorer les examens <Icon name="arrow" size={18} /></Link>
                        {!user && <Link to="/auth/register" className="btn btn-secondary">Créer un compte gratuit</Link>}
                    </div>
                </section>

                <section className="home-features" aria-label="Fonctionnalités">
                    {FEATURES.map((feature) => <FeatureItem key={feature.title} feature={feature} />)}
                </section>
            </div>
        </div>
    );
}
