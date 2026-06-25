# Industry project report outline

## Title

AOT Security Platform: Privacy-Aware Employee Face Verification and Intrusion Review

## Problem statement

Organizations need an auditable method to verify authorized personnel and review
unknown-person events. The sponsor supplied the operational problem context; real
employee biometric data was not supplied because of privacy constraints.

## Objectives

- Consent-based enrollment of multiple face samples per employee
- Real-time verification with unknown-person and spoof detection
- Persistent evidence, review status, analytics, and audit trails
- Secure role-based operations and reproducible deployment
- Quantitative FAR, FRR, accuracy, and latency evaluation

## ML pipeline

1. OpenCV detects and crops a face.
2. Blur, lighting, face-size, and one-face enrollment checks reject poor samples.
3. MiniFASNet estimates whether the RGB image is live or a presentation attack.
4. TensorFlow FaceNet512 produces a normalized 512-dimensional embedding.
5. scikit-learn nearest neighbors finds the closest enrolled embedding using cosine
   similarity.
6. A measured threshold decides authorized employee versus unknown person.

This is an open-set verification design. Adding an employee adds embeddings without
retraining the FaceNet network.

## Software architecture

- React/Mantine dashboard and camera capture
- FastAPI/Pydantic REST API
- JWT authentication, Argon2 hashes, and admin/operator/auditor roles
- SQLAlchemy/Alembic persistence on SQLite or PostgreSQL
- Protected evidence files, consent metadata, audit records, and purge workflow
- Docker Compose local deployment and documented AWS production architecture

## Evaluation protocol

Report the following only after running `backend.ml.evaluate` on consented/licensed
data:

| Metric | Result |
|---|---|
| Identities | Pending dataset collection |
| Genuine comparisons | Pending |
| Impostor comparisons | Pending |
| Recommended threshold | Pending |
| FAR | Pending |
| FRR | Pending |
| Accuracy | Pending |
| Mean/P95 latency | Pending |

Never replace “Pending” with invented figures.

## Current limitations

- No company employee biometric dataset was supplied.
- Passive RGB liveness is probabilistic and should be combined with depth/IR or an
  active challenge for high-security deployment.
- The AWS architecture is documented but resources are not yet provisioned.
- Accuracy must be calibrated on the target camera, lighting, and population.

## Interview summary

“I converted an initial one-face proof of concept into a database-backed security
platform. I implemented multi-sample FaceNet embeddings, nearest-neighbor open-set
matching, anti-spoofing, persistent events, analytics, consent, RBAC, audit logs,
automated tests, Docker packaging, and an AWS deployment design. Because the sponsor
did not provide employee biometric data, I explicitly separated the secure enrollment
gallery from licensed evaluation data instead of fabricating a company dataset.”
