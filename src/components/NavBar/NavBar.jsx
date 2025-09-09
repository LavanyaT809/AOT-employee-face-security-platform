
import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import styles from './NavBar.module.css';

const NavBar = () => {
  const location = useLocation();
  const isHomePage = location.pathname === '/';

  const navBarClassName = isHomePage
    ? `${styles.navBar} ${styles.homeNavBar}`
    : styles.navBar;

  return (
    <nav className={navBarClassName}>
      <div className={styles.logo}>
        <Link to="/">AoT Solutions</Link>
      </div>
      <ul className={styles.navLinks}>
        <li>
          <Link to="/">Home</Link>
        </li>
        <li>
          <Link to="/dashboard">Dashboard</Link>
        </li>
        <li>
          <Link to="/contact">Contact</Link>
        </li>
      </ul>
    </nav>
  );
};

export default NavBar;
