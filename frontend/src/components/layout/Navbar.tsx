import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { useDarkModeStore } from '../../store/darkModeStore';

export function Navbar() {
    const { user, logout, isInitialized } = useAuthStore();
    const navigate = useNavigate();
    const { isDark, toggle } = useDarkModeStore();

    const handleLogout = () => {
        logout();
        navigate('/auth/login');
    };

    const navStyle: React.CSSProperties = {
        position: 'sticky',
        top: 0,
        zIndex: 50,
        background: 'var(--bg-nav)',
        backdropFilter: 'blur(16px)',
        WebkitBackdropFilter: 'blur(16px)',
        borderBottom: '1px solid var(--border-nav)',
        padding: '0 1.5rem',
        transition: 'background 0.3s ease, border-color 0.3s ease',
    };

    const innerStyle: React.CSSProperties = {
        maxWidth: 1200,
        margin: '0 auto',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        height: '4rem',
    };

    const DarkToggle = () => (
        <button
            onClick={toggle}
            className="dark-toggle"
            title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
            aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
        >
            {isDark ? '☀️' : '🌙'}
        </button>
    );

    if (!isInitialized) {
        return (
            <nav style={navStyle}>
                <div style={innerStyle}>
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
                    <DarkToggle />
                </div>
            </nav>
        );
    }

    return (
        <nav style={navStyle}>
            <div style={innerStyle}>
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
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <Link to="/exams" className="btn-ghost" style={{
                        textDecoration: 'none',
                        padding: '0.5rem 0.75rem',
                        borderRadius: 'var(--radius-md)',
                        fontSize: '0.875rem',
                        fontWeight: 500,
                        color: 'var(--text-muted)',
                        display: 'inline-flex',
                        alignItems: 'center',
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
                                    color: 'var(--text-muted)',
                                    display: 'inline-flex',
                                    alignItems: 'center',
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
                                    color: 'var(--text-muted)',
                                    display: 'inline-flex',
                                    alignItems: 'center',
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
                                    flexShrink: 0,
                                }}>
                                    {user.full_name.charAt(0).toUpperCase()}
                                </div>
                                <span style={{ fontSize: '0.875rem', fontWeight: 500, color: 'var(--text-muted)' }}>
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

                    {/* Dark Mode Toggle */}
                    <DarkToggle />
                </div>
            </div>
        </nav>
    );
}
