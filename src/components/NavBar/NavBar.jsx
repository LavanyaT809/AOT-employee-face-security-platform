import { Link, useLocation } from 'react-router-dom';
import { IconShieldCheck } from '@tabler/icons-react';
import styles from './NavBar.module.css';

export default function NavBar() {
  const location = useLocation();
  const isHomePage = location.pathname === '/';

  return (
    <nav className={`${styles.navBar} ${isHomePage ? styles.homeNavBar : ''}`}>
      <Link to="/" className={styles.logo}>
        <span><IconShieldCheck size={21} /></span>
        <div>AOT <strong>SECURITY</strong><small>Workplace intelligence</small></div>
      </Link>
      <div className={styles.navLinks}>
        <Link to="/">Platform</Link>
        <Link to="/contact">Contact</Link>
        <Link to="/login" className={styles.signIn}>Secure sign in</Link>
      </div>
    </nav>
  );
}
