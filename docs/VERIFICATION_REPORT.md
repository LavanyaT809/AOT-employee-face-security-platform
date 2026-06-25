# Verification report — 22 June 2026

## Passed

- Frontend ESLint
- Frontend Vite production build with vendor code splitting
- Python syntax compilation
- Seven automated security/API/analytics/metric/notification tests
- 64% backend statement coverage
- SQLAlchemy CRUD and foreign-key behavior
- Alembic upgrade, downgrade, head, and drift checks
- Dependency consistency (`pip check`)
- JWT authentication and admin/operator/auditor authorization
- Consent enforcement and protected biometric purge
- FaceNet512 512-dimensional embedding generation
- Same-face cosine similarity test (`~1.0`)
- MiniFASNet liveness integration (`0.9813` on the available local image)
- Persistent recognized/intruder/spoof events and analytics
- Continuous four-second monitoring with camera location metadata
- Asynchronous owner email content, retry tracking, and SQL notification status
- Login/dashboard browser rendering with no console errors
- Docker Compose YAML static parsing

## Pending external verification

- Docker image build/runtime: Docker Desktop is not installed on this computer.
- FAR/FRR/accuracy on multiple identities: licensed/consented evaluation data is not
  present yet.
- AWS deployment: no account, region, billing approval, domain, or cloud resources
  have been authorized/provisioned.
- Live SMTP delivery: requires the owner's private SMTP/app-password configuration.
- Production hardware/camera calibration, load, penetration, restoration, and legal
  compliance audits.

The pending items must remain visible in presentations and reports until evidence is
collected. They do not invalidate the working local prototype.
