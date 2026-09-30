import { useState } from 'react';
import { useNavigate, Link, useLocation } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { readApiError } from '../api/errors';

export function AuthPage() {
    const location = useLocation();
    const isLogin = location.pathname === '/auth/login';
    const navigate = useNavigate();
    const { login, register, isLoading } = useAuthStore();

    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [fullName, setFullName] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        try {
            if (isLogin) {
                await login(email, password);
            } else {
                await register(email, password, fullName);
            }
            navigate('/exams');
        } catch (err: unknown) {
            setError(readApiError(err, 'Une erreur est survenue').message);
        }
    };

    return (
        <div className="page-wrapper auth-shell">
            <div className="glass-card auth-panel">
                <div className="auth-heading">
                    <span className="home-eyebrow">TuniBAC AI · Espace étudiant</span>
                    <h1>{isLogin ? 'Connexion' : 'Créer un compte'}</h1>
                    <p>
                        {isLogin
                            ? 'Accède à tes corrections et follow-up'
                            : 'Commence à pratiquer le BAC Informatique'}
                    </p>
                </div>

                {error && <div className="auth-error" role="alert">{error}</div>}

                <form onSubmit={handleSubmit} className="auth-form">
                    {!isLogin && (
                        <div className="auth-field">
                            <label htmlFor="auth-name">Nom complet</label>
                            <input id="auth-name" type="text" className="input-field" placeholder="Ahmed Ben Ali"
                                value={fullName} onChange={(e) => setFullName(e.target.value)} required />
                        </div>
                    )}
                    <div className="auth-field">
                        <label htmlFor="auth-email">Email</label>
                        <input id="auth-email" type="email" className="input-field" placeholder="ton.email@exemple.tn"
                            value={email} onChange={(e) => setEmail(e.target.value)} required />
                    </div>
                    <div className="auth-field">
                        <label htmlFor="auth-password">Mot de passe</label>
                        <input id="auth-password" type="password" className="input-field" placeholder="••••••••"
                            value={password} onChange={(e) => setPassword(e.target.value)} required minLength={6} />
                    </div>
                    <button type="submit" className="btn btn-primary auth-submit" disabled={isLoading}>
                        {isLoading ? <span><span className="spinner" /> Chargement...</span> : isLogin ? 'Se connecter' : 'Créer mon compte'}
                    </button>
                </form>

                <p className="auth-footer">
                    {isLogin ? (
                        <>Pas encore de compte ? <Link to="/auth/register">S'inscrire</Link></>
                    ) : (
                        <>Déjà un compte ? <Link to="/auth/login">Se connecter</Link></>
                    )}
                </p>
            </div>
        </div>
    );
}
