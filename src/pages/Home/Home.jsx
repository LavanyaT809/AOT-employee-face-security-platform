import { Link } from 'react-router-dom';
import {
  IconArrowRight,
  IconBell,
  IconCamera,
  IconCheck,
  IconDatabase,
  IconShieldCheck,
} from '@tabler/icons-react';
import styles from './Home.module.css';

const capabilities = [
  {
    icon: <IconCamera size={23} />,
    title: 'Continuous verification',
    text: 'Operator-controlled camera monitoring checks consented employee identities in real time.',
  },
  {
    icon: <IconShieldCheck size={23} />,
    title: 'Layered face security',
    text: 'FaceNet identity matching works with passive liveness checks and confidence-based review.',
  },
  {
    icon: <IconBell size={23} />,
    title: 'Actionable owner alerts',
    text: 'Unknown-person events send a protected photo, timestamp, location, and event reference.',
  },
  {
    icon: <IconDatabase size={23} />,
    title: 'Auditable operations',
    text: 'SQL-backed employees, events, review notes, notification status, and access audit trails.',
  },
];

export default function Home() {
  return (
    <main className={styles.page}>
      <section className={styles.hero}>
        <div className={styles.glowOne} />
        <div className={styles.glowTwo} />
        <div className={styles.heroGrid}>
          <div className={styles.heroCopy}>
            <div className={styles.eyebrow}><span /> Workplace security intelligence</div>
            <h1>Know who enters.<br /><em>Act when it matters.</em></h1>
            <p className={styles.lead}>
              A consent-first employee identity and intrusion response platform built for
              controlled workplace access, rapid alerting, and accountable security review.
            </p>
            <div className={styles.actions}>
              <Link to="/login" className={styles.primaryAction}>
                Secure sign in <IconArrowRight size={18} />
              </Link>
              <a href="#capabilities" className={styles.secondaryAction}>Explore platform</a>
            </div>
            <div className={styles.trustRow}>
              <span><IconCheck size={16} /> Role-based access</span>
              <span><IconCheck size={16} /> Consent records</span>
              <span><IconCheck size={16} /> Protected evidence</span>
            </div>
          </div>

          <div className={styles.productCard} aria-label="Security operations preview">
            <div className={styles.cardTop}>
              <div><span className={styles.liveDot} /> System operational</div>
              <span>Main Entrance</span>
            </div>
            <div className={styles.cameraView}>
              <div className={styles.scanFrame}>
                <span className={styles.cornerOne} />
                <span className={styles.cornerTwo} />
                <div className={styles.faceMark} />
                <div className={styles.scanLine} />
              </div>
              <div className={styles.cameraLabel}><IconCamera size={15} /> Operator-controlled camera</div>
            </div>
            <div className={styles.cardMetrics}>
              <div><span>Identity engine</span><strong>FaceNet512</strong></div>
              <div><span>Event storage</span><strong>SQL audit trail</strong></div>
              <div><span>Alert state</span><strong className={styles.good}>Ready</strong></div>
            </div>
          </div>
        </div>
      </section>

      <section className={styles.proofBar}>
        <div><strong>Real-time</strong><span>identity decisions</span></div>
        <div><strong>Photo + context</strong><span>owner notifications</span></div>
        <div><strong>SQLite / PostgreSQL</strong><span>portable data layer</span></div>
        <div><strong>RBAC + audit</strong><span>controlled operations</span></div>
      </section>

      <section className={styles.capabilities} id="capabilities">
        <div className={styles.sectionIntro}>
          <div className={styles.sectionLabel}>Platform capabilities</div>
          <h2>Security operations that remain explainable.</h2>
          <p>Every automated result is paired with confidence, evidence, location, time, and a human review workflow.</p>
        </div>
        <div className={styles.capabilityGrid}>
          {capabilities.map(({ icon, title, text }, index) => (
            <article className={styles.capabilityCard} key={title}>
              <div className={styles.capabilityNumber}>0{index + 1}</div>
              <div className={styles.iconBox}>{icon}</div>
              <h3>{title}</h3>
              <p>{text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.responsibleBanner}>
        <div>
          <span>Responsible deployment</span>
          <h2>Built as a production-oriented, industry-sponsored academic prototype.</h2>
        </div>
        <p>
          Biometric enrollment requires consent. High-security deployments should add
          depth/IR sensing, formal accuracy validation, legal review, and managed cloud infrastructure.
        </p>
      </section>

      <footer className={styles.footer}>
        <div><IconShieldCheck size={21} /> <strong>AOT Security Platform</strong></div>
        <span>Consent-first identity · Evidence-led response</span>
      </footer>
    </main>
  );
}
