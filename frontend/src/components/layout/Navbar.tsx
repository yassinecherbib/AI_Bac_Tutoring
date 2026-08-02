import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { useDarkModeStore } from '../../store/darkModeStore';

const DarkToggle = () => {
    const { isDark, toggle } = useDarkModeStore();
    return (
        <button
            onClick={toggle}
            className="dark-toggle"
            title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
            aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
        >
            {isDark ? '☀️' : '🌙'}
        </button>
    );
};

export function Navbar() {
    const { user, logout, isInitialized } = useAuthStore();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/auth/login');
    };

    return (
        <nav className="navbar">
            <div className="navbar-inner">
                {/* Logo */}
                <Link to="/" className="navbar-logo">
                    <span style={{ fontSize: '1.5rem' }}>🎓</span>
                    <span className="navbar-logo-text">
                        TuniBAC AI
                    </span>
                </Link>

                {/* Navigation Links */}
                {!isInitialized ? (
                    <div className="navbar-actions">
                        <DarkToggle />
                    </div>
                ) : (
                    <div className="navbar-actions">
                        <Link to="/exams" className="nav-link">
                            📚 Examens
                        </Link>

                        {user ? (
                            <>
                                {user.role === 'ADMIN' && (
                                    <Link to="/admin" className="nav-link">
                                        ⚙️ Admin
                                    </Link>
                                )}

                                {user.role !== 'ADMIN' && (
                                    <Link to="/concept-gaps" className="nav-link">
                                        🧩 Mes Lacunes
                                    </Link>
                                )}

                                <div className="user-profile">
                                    <div className="user-avatar">
                                        {user.full_name.charAt(0).toUpperCase()}
                                    </div>
                                    <span className="user-name">
                                        {user.full_name}
                                    </span>
                                    <button onClick={handleLogout} className="btn-logout" title="Déconnexion">
                                        Déconnexion
                                    </button>
                                </div>
                            </>
                        ) : (
                            <Link to="/auth/login" className="btn-login">
                                Se connecter
                            </Link>
                        )}

                        <DarkToggle />
                    </div>
                )}
            </div>
        </nav>
    );
}
