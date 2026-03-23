import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';

export function Navbar() {
    const { user, logout, isInitialized } = useAuthStore();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/auth/login');
    };

    if (!isInitialized) {
        return (
            <nav style={{
                position: 'sticky',
                top: 0,
                zIndex: 50,
                background: 'rgba(255,255,255,0.8)',
                backdropFilter: 'blur(16px)',
                borderBottom: '1px solid var(--gray-200)',
                padding: '0 1.5rem',
            }}>
                <div style={{
                    maxWidth: 1200,
                    margin: '0 auto',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    height: '4rem',
                }}>
                    <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <span style={{ fontSize: '1.5rem' }}>🎓</span>
                        <span style={{
                            fontSize: '1.25rem',
                            fontWeight: 800,
                            background: 'linear-gradient(135deg, var(--primary-600), var(--primary-800))',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                        }}>
                            TuniBAC AI
                        </span>
                    </Link>
                </div>
            </nav>
        );
    }

    return (
        <nav style={{
            position: 'sticky',
            top: 0,
            zIndex: 50,
            background: 'rgba(255,255,255,0.8)',
            backdropFilter: 'blur(16px)',
            borderBottom: '1px solid var(--gray-200)',
            padding: '0 1.5rem',
        }}>
            <div style={{
                maxWidth: 1200,
                margin: '0 auto',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                height: '4rem',
            }}>
                {/* Logo */}
                <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span style={{ fontSize: '1.5rem' }}>🎓</span>
                    <span style={{
                        fontSize: '1.25rem',
                        fontWeight: 800,
                        background: 'linear-gradient(135deg, var(--primary-600), var(--primary-800))',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                    }}>
                        TuniBAC AI
                    </span>
                </Link>

                {/* Navigation Links */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                    <Link to="/exams" className="btn-ghost" style={{
                        textDecoration: 'none',
                        padding: '0.5rem 0.75rem',
                        borderRadius: 'var(--radius-md)',
                        fontSize: '0.875rem',
                        fontWeight: 500,
                        color: 'var(--gray-600)',
                    }}>
                        📚 Examens
                    </Link>

                    {user ? (
                        <>
                            {user.role === 'ADMIN' && (
                                <Link to="/admin" className="btn-ghost" style={{
                                    textDecoration: 'none',
                                    padding: '0.5rem 0.75rem',
                                    borderRadius: 'var(--radius-md)',
                                    fontSize: '0.875rem',
                                    fontWeight: 500,
                                    color: 'var(--gray-600)',
                                }}>
                                    ⚙️ Admin
                                </Link>
                            )}

                            {user.role !== 'ADMIN' && (
                                <Link to="/concept-gaps" className="btn-ghost" style={{
                                    textDecoration: 'none',
                                    padding: '0.5rem 0.75rem',
                                    borderRadius: 'var(--radius-md)',
                                    fontSize: '0.875rem',
                                    fontWeight: 500,
                                    color: 'var(--gray-600)',
                                }}>
                                    🧩 Mes Lacunes
                                </Link>
                            )}

                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                <div style={{
                                    width: 32,
                                    height: 32,
                                    borderRadius: '50%',
                                    background: 'linear-gradient(135deg, var(--primary-400), var(--primary-600))',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    color: 'white',
                                    fontSize: '0.75rem',
                                    fontWeight: 700,
                                }}>
                                    {user.full_name.charAt(0).toUpperCase()}
                                </div>
                                <span style={{ fontSize: '0.875rem', fontWeight: 500, color: 'var(--gray-700)' }}>
                                    {user.full_name}
                                </span>
                                <button onClick={handleLogout} className="btn btn-ghost" style={{ fontSize: '0.8rem', padding: '0.4rem 0.75rem' }}>
                                    Déconnexion
                                </button>
                            </div>
                        </>
                    ) : (
                        <Link to="/auth/login" className="btn btn-primary" style={{ textDecoration: 'none', fontSize: '0.85rem' }}>
                            Se connecter
                        </Link>
                    )}
                </div>
            </div>
        </nav>
    );
}
