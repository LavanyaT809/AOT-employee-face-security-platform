
import React from 'react';
import { Link } from 'react-router-dom';
import styles from './Home.module.css';

const Home = () => {
  return (
    <div className={styles.homeContainer}>
      <div className={styles.heroSection}>
        <h1>Welcome to AoT Solutions</h1>
        <p>
        Your intelligent partner for secure and efficient pharmaceutical operations. <br />
        We ensure safety and integrity with cutting-edge data analysis.
        </p>
        <Link to="/dashboard" className={styles.learnMoreButton}>
          Learn More
        </Link>
      </div>
    </div>
  );
};

export default Home;
