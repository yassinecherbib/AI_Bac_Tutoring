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
        <div className="page-wrapper" style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            minHeight: 'calc(100vh - 4rem)',
        }}>
            <div className="glass-card animate-slide-up" style={{
                width: '100%',
                maxWidth: 420,
                padding: '2.5rem',
            }}>
                <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
                    <div style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>🎓</div>
                    <h1 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--gray-900)' }}>
                        {isLogin ? 'Connexion' : 'Créer un compte'}
                    </h1>
                    <p style={{ fontSize: '0.875rem', color: 'var(--gray-500)', marginTop: '0.5rem' }}>
                        {isLogin
                            ? 'Accède à tes corrections et follow-up'
                            : 'Commence à pratiquer le BAC Informatique'}
                    </p>
                </div>

                {error && (
                    <div style={{
                        padding: '0.75rem 1rem',
                        borderRadius: 'var(--radius-md)',
                        background: 'var(--error-50)',
                        color: 'var(--error-600)',
                        fontSize: '0.85rem',
                        marginBottom: '1.25rem',
                        border: '1px solid #fecaca',
                    }}>
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    {!isLogin && (
                        <div>
                            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--gray-700)', marginBottom: '0.375rem' }}>
                                Nom complet
                            </label>
                            <input
                                type="text"
                                className="input-field"
                                placeholder="Ahmed Ben Ali"
                                value={fullName}
                                onChange={(e) => setFullName(e.target.value)}
                                required
                            />
                        </div>
                    )}
                    <div>
                        <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--gray-700)', marginBottom: '0.375rem' }}>
                            Email
                        </label>
                        <input
                            type="email"
                            className="input-field"
                            placeholder="ton.email@exemple.tn"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--gray-700)', marginBottom: '0.375rem' }}>
                            Mot de passe
                        </label>
                        <input
                            type="password"
                            className="input-field"
                            placeholder="••••••••"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            minLength={6}
                        />
                    </div>

                    <button
                        type="submit"
                        className="btn btn-primary"
                        disabled={isLoading}
                        style={{ width: '100%', padding: '0.75rem', fontSize: '0.95rem', marginTop: '0.5rem' }}
                    >
                        {isLoading ? (
                            <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                <span className="spinner" /> Chargement...
                            </span>
                        ) : isLogin ? (
                            'Se connecter'
                        ) : (
                            "Créer mon compte"
                        )}
                    </button>
                </form>

                <p style={{
                    textAlign: 'center',
                    fontSize: '0.85rem',
                    color: 'var(--gray-500)',
                    marginTop: '1.5rem',
                }}>
                    {isLogin ? (
                        <>Pas encore de compte ?{' '}
                            <Link to="/auth/register" style={{ color: 'var(--primary-600)', fontWeight: 600 }}>
                                S'inscrire
                            </Link>
                        </>
                    ) : (
                        <>Déjà un compte ?{' '}
                            <Link to="/auth/login" style={{ color: 'var(--primary-600)', fontWeight: 600 }}>
                                Se connecter
                            </Link>
                        </>
                    )}
                </p>
            </div>
        </div>
    );
}
