# AOT Employee Face Security Platform

Production-oriented employee face recognition and intrusion alert platform built for an industry-sponsored academic project. The system supports consent-based employee enrollment, live camera verification, intruder detection, passive anti-spoofing, SQL-backed event history, evidence storage, role-based access, and email notification to the security owner.

> Project status: industry-sponsored academic proof of concept. The platform is designed using production-style architecture and deployment practices, but it has not undergone formal biometric accuracy certification, security penetration testing, or legal compliance audit.

## Project Overview

Organizations need a reliable way to monitor restricted areas, identify authorized employees, and quickly respond when an unknown person enters. Manual monitoring is slow, inconsistent, and does not always maintain searchable evidence for later review.

This project converts a normal webcam-based entry point into a security monitoring platform. Authorized employees are registered with consent, multiple face samples are enrolled, and every live camera check is processed through a face recognition and liveness pipeline. Recognized employees are logged normally, while unknown persons are recorded as intruder events and the owner receives an immediate email alert with timestamp and captured evidence.

The project answers practical security questions such as:

- Is the person at the camera an enrolled employee?
- Is the face likely live or a possible photo/screen replay?
- When did the event happen and at which camera location?
- Was an owner alert sent successfully?
- Which events still need review?
- Can all security events be queried later from SQL?

## Business Problem

Security teams often depend on manual checks, CCTV review, or basic camera systems that only record footage. These approaches create operational gaps:

- Unknown persons may not be noticed immediately.
- Evidence is scattered across files or camera recordings.
- Employee identity verification is not connected to an auditable database.
- Manual review takes time after an incident.
- Alerts are not automatically triggered when a suspicious event occurs.
- There is no single dashboard for employee enrollment, event history, and review status.

This system solves the problem by combining face recognition, liveness detection, SQL event logging, and email alerting into one dashboard.

## Business Value

The platform helps security and operations teams:

- Verify enrolled employees using live camera input.
- Detect and log unknown persons as intruders.
- Send immediate email alerts to the owner/security lead.
- Store timestamped event evidence for later investigation.
- Maintain employee enrollment records with biometric consent.
- Track alert delivery status and review status in SQL.
- Run locally for demonstration and through Docker/PostgreSQL for production-style deployment.

## Project Highlights

| Area | Implementation |
|---|---|
| Application type | Full-stack security monitoring platform |
| Frontend | React dashboard with employee, analytics, live monitoring, and event review screens |
| Backend | FastAPI REST API with JWT authentication and role-based access |
| Database | SQLite for local development, PostgreSQL for Docker deployment |
| ML pipeline | OpenCV face detection, DeepFace FaceNet512 embeddings, scikit-learn nearest-neighbor matching |
| Liveness | DeepFace MiniFASNet anti-spoofing with CPU PyTorch runtime |
| Alerts | Gmail SMTP email notification with event details and captured evidence |
| Deployment | Docker Compose with frontend, backend, and PostgreSQL services |
| Auditability | Employee records, face samples, security events, alert status, and audit logs |

## Screenshots

| Landing Page | Login Page |
|---|---|
| ![Landing Page](docs/screenshots/01_landing_page.png) | ![Login Page](docs/screenshots/02_login_page.png) |

| Dashboard Overview | Employee Management |
|---|---|
| ![Dashboard Overview](docs/screenshots/03_dashboard_overview.png) | ![Employee Management](docs/screenshots/04_employee_management.png) |

| Face Enrollment | Live Employee Recognition |
|---|---|
| ![Face Enrollment](docs/screenshots/05_face_enrollment.png) | ![Live Employee Recognition](docs/screenshots/06_live_employee_recognized.png) |

| Intruder Detection | Security Event History |
|---|---|
| ![Intruder Detection](docs/screenshots/07_intruder_detection_popup.png) | ![Security Event History](docs/screenshots/08_security_event_history.png) |

| Owner Email Alert |
|---|
| ![Owner Email Alert](docs/screenshots/09_email_alert_received.png) |

## How to Run the Project

There are two ways to run this project:

- **Local development mode**: useful while editing code.
- **Docker/PostgreSQL mode**: recommended for demo, GitHub review, and production-style execution.

### Option 1: Run with Docker and PostgreSQL

This is the recommended mode for demonstrating the industry-ready version.

Requirements:

- Docker Desktop
- Git
- `.env` file created from `.env.example`

Start all services:

```powershell
docker compose up --build -d
```

Create the first admin user:

```powershell
docker compose exec backend python -m backend.scripts.bootstrap_admin --username admin --full-name "System Administrator"
```

Open the application:

```text
http://localhost:8080
```

Check running containers:

```powershell
docker compose ps
```

Stop the project:

```powershell
docker compose down
```

### Option 2: Run Locally for Development

Requirements:

- Python 3.10
- Node.js 20+
- PowerShell

Install backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
```

Install frontend dependencies:

```powershell
npm ci
```

Create `.env`:

```powershell
Copy-Item .env.example .env
```

Run database migrations:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Create the first admin user:

```powershell
.\.venv\Scripts\python.exe -m backend.scripts.bootstrap_admin --username admin --full-name "System Administrator"
```

Start backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

Start frontend in another terminal:

```powershell
npm run dev -- --host 127.0.0.1
```

Open:

```text
http://127.0.0.1:5173/login
```

## Tech Stack

| Area | Tools / Libraries | Purpose |
|---|---|---|
| Frontend | React, Vite | Builds the web dashboard and live monitoring interface |
| UI | Mantine, Recharts | Professional components, forms, cards, charts, and analytics views |
| Backend | FastAPI, Pydantic | REST APIs for login, employee management, detection, events, and analytics |
| Database | PostgreSQL, SQLite | PostgreSQL for containerized production-style deployment; SQLite for local development |
| ORM / Migration | SQLAlchemy, Alembic | Database models, relationships, constraints, and schema migrations |
| Authentication | JWT, Argon2 | Secure login tokens and password hashing |
| Face detection | OpenCV | Detects and crops the face from camera or uploaded images |
| Face embeddings | DeepFace FaceNet512, TensorFlow | Converts faces into numerical embeddings for comparison |
| Face matching | scikit-learn NearestNeighbors | Compares live face embedding with enrolled employee embeddings |
| Liveness detection | DeepFace MiniFASNet, PyTorch CPU | Helps identify possible photo/screen replay attacks |
| Email | SMTP / Gmail App Password | Sends intruder alerts to the owner |
| Deployment | Docker, Docker Compose, Nginx | Runs frontend, backend, and PostgreSQL consistently across machines |

## Project Structure

```text
AOT Employee Face Security Platform/
|-- README.md
|-- package.json
|-- package-lock.json
|-- vite.config.js
|-- docker-compose.yml
|-- alembic.ini
|-- .env.example
|-- docker/
|   |-- backend.Dockerfile
|   |-- frontend.Dockerfile
|   |-- nginx.conf
|-- backend/
|   |-- server.py
|   |-- config.py
|   |-- database.py
|   |-- models.py
|   |-- schemas.py
|   |-- auth.py
|   |-- face_engine.py
|   |-- detection.py
|   |-- notifications.py
|   |-- image_io.py
|   |-- requirements.txt
|   |-- requirements-dev.txt
|   |-- routers/
|   |   |-- employees.py
|   |-- migrations/
|   |   |-- versions/
|   |-- scripts/
|   |   |-- bootstrap_admin.py
|   |-- tests/
|   |   |-- test_notifications.py
|   |   |-- test_liveness_sequence.py
|-- src/
|   |-- main.jsx
|   |-- App.jsx
|   |-- AuthProvider.jsx
|   |-- auth-context.js
|   |-- ErrorBoundary.jsx
|   |-- components/
|   |   |-- Dashboard/
|   |   |-- NavBar/
|   |-- pages/
|   |   |-- Home/
|   |   |-- Login/
|   |   |-- Contact/
|-- public/
|-- scripts/
|   |-- setup_local.ps1
|   |-- start_demo.ps1
|   |-- configure_docker.ps1
|   |-- verify_project.ps1
|-- docs/
|   |-- SECURITY.md
|   |-- DATASET_AND_EVALUATION.md
|   |-- AWS_DEPLOYMENT.md
|   |-- PROJECT_REPORT.md
|   |-- BEGINNER_PROJECT_MAP.md
|   |-- DEMO_GUIDE.md
|   |-- VERIFICATION_REPORT.md
|-- storage/              # ignored: runtime evidence images
|-- known_faces/          # ignored: enrolled biometric samples
|-- .venv/                # ignored: local Python environment
|-- node_modules/         # ignored: local Node dependencies
```

## End-to-End Workflow

```mermaid
flowchart LR
    Admin["Admin Login"] --> Employee["Register Employee + Consent"]
    Employee --> Samples["Enroll 5+ Face Samples"]
    Camera["Live Camera / Capture"] --> FaceDetect["OpenCV Face Detection"]
    FaceDetect --> Liveness["MiniFASNet Liveness Check"]
    Liveness --> Embed["FaceNet512 Embedding"]
    Samples --> DB[("PostgreSQL / SQLite")]
    Embed --> Match["scikit-learn Similarity Matching"]
    DB --> Match
    Match --> Recognized["Recognized Employee Event"]
    Match --> Intruder["Intruder Event"]
    Recognized --> DB
    Intruder --> Evidence["Store Evidence Photo"]
    Evidence --> Alert["Send Owner Email Alert"]
    Alert --> DB
    DB --> Dashboard["Dashboard + Event Review"]
```

## System Architecture

```mermaid
flowchart TB
    Browser["React + Mantine Frontend"] --> Nginx["Nginx Container"]
    Nginx --> API["FastAPI Backend Container"]
    API --> Auth["JWT + Argon2 + RBAC"]
    API --> ML["OpenCV + FaceNet512 + MiniFASNet + scikit-learn"]
    API --> Postgres[("PostgreSQL Container")]
    API --> Storage[("Evidence + Known Faces Volumes")]
    API --> SMTP["Gmail SMTP Alert Service"]
```

## Key Features

### 1. Secure Admin Authentication

- First admin bootstrap script.
- Passwords stored using Argon2 hashing.
- JWT-based protected API access.
- Role-ready structure for admin, operator, and auditor access.

### 2. Employee Registration and Consent

- Employee code, name, department, designation, and optional email.
- Biometric consent timestamp and reference.
- Active/inactive employee lifecycle.
- SQL-backed employee records.

### 3. Multi-Sample Face Enrollment

- Supports enrolling multiple images per employee.
- Recommended minimum: 5 samples per employee.
- Quality checks for lighting, sharpness, and face size.
- Duplicate image prevention using checksum.
- Face embeddings stored in SQL for matching.

### 4. Live Face Verification

- Camera starts only when user clicks capture/monitoring.
- System checks one-time capture or continuous monitoring.
- Recognized employee events are stored with confidence score.
- Unknown faces are classified as intruder events.

### 5. Liveness and Anti-Spoofing

- Passive RGB-camera anti-spoofing using MiniFASNet.
- Helps detect possible photo or screen replay attacks.
- Uses confirmation logic to reduce false spoof alerts.
- Documented limitation: RGB-only liveness is not perfect; high-security deployments should combine this with IR/depth cameras or active challenge-response.

### 6. Intruder Alerting

- Intruder event creates SQL record.
- Evidence image is stored.
- Owner receives email alert with event details and timestamp.
- Notification status is tracked in SQL as `sent`, `failed`, `queued`, `disabled`, or `not_required`.

### 7. PostgreSQL Event History

Security events are queryable directly from PostgreSQL:

```sql
select
  de.event_type,
  coalesce(e.full_name, 'Unknown person') as identity,
  de.confidence,
  de.notification_status,
  de.detected_at
from detection_events de
left join employees e on de.employee_id = e.id
order by de.detected_at desc
limit 5;
```

Example verified output:

| event_type | identity | confidence | notification_status |
|---|---|---:|---|
| intruder | Unknown person | 0.5301 | sent |
| recognized | Lavanya Tuptewar | 0.7109 | not_required |

## Database Design

Core tables include:

| Table | Purpose |
|---|---|
| users | Admin/operator/auditor accounts |
| employees | Employee identity and consent records |
| face_samples | Enrolled face samples, embeddings, quality, and liveness metadata |
| cameras | Camera/location configuration |
| detection_events | Recognized, intruder, spoof, and system events |
| audit_logs | Administrative actions and traceability |

## Local Development Setup

Requirements:

- Python 3.10
- Node.js 20+
- PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
npm ci
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Generate a private JWT secret and place it in `.env`:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Create the first administrator:

```powershell
.\.venv\Scripts\python.exe -m backend.scripts.bootstrap_admin --username admin --full-name "System Administrator"
```

Run backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

Run frontend:

```powershell
npm run dev -- --host 127.0.0.1
```

Open:

```text
http://127.0.0.1:5173/login
```

## Docker + PostgreSQL Deployment

Docker Compose runs:

- PostgreSQL database
- FastAPI backend
- React production frontend served by Nginx

Create/update `.env` with:

```env
JWT_SECRET=your-private-secret
POSTGRES_PASSWORD=your-private-postgres-password
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-gmail-app-password
ALERT_RECIPIENT=owner-email@gmail.com
```

Start the stack:

```powershell
docker compose up --build -d
```

Create admin inside Docker/PostgreSQL:

```powershell
docker compose exec backend python -m backend.scripts.bootstrap_admin --username admin --full-name "System Administrator"
```

Open:

```text
http://localhost:8080
```

Check containers:

```powershell
docker compose ps
```

Verify stored events in PostgreSQL:

```powershell
docker compose exec database psql -U aot_user -d aot_security -c "select de.event_type, coalesce(e.full_name, 'Unknown person') as identity, de.confidence, de.notification_status, de.detected_at from detection_events de left join employees e on de.employee_id = e.id order by de.detected_at desc limit 5;"
```

## API Documentation

When the backend is running locally:

```text
http://127.0.0.1:8000/docs
```

Protected API routes require a valid JWT bearer token.

## Testing and Verification

Backend tests:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Frontend checks:

```powershell
npm run lint
npm run build
```

Docker verification:

```powershell
docker compose ps
docker compose logs --tail=80 backend
docker compose logs --tail=80 frontend
```

## Demo Script

1. Start Docker stack.
2. Login as admin.
3. Register employee with consent.
4. Enroll 5 clear face samples.
5. Run live capture with enrolled employee.
6. Show recognized event in dashboard.
7. Run capture with unknown person.
8. Show intruder event.
9. Show email alert received by owner.
10. Query PostgreSQL to prove event storage.

## Responsible Dataset Note

This project is designed for organization-controlled employee enrollment with consent. A real deployment should only enroll employees who have agreed to biometric processing according to applicable organizational policy and law.

For demo and academic evaluation, use consent-based participant images or a properly licensed face dataset. Do not claim that a company supplied employee biometric data unless that is true.

## Security and Privacy Notes

- `.env` is ignored and must never be committed.
- Local databases, known faces, evidence images, and model artifacts are ignored.
- Passwords are stored as hashes, not plain text.
- Email credentials should use Gmail App Passwords, not the main Gmail password.
- Production deployment should use HTTPS, secure secrets management, backup policy, monitoring, and stricter camera/device controls.

## Deployment Roadmap

The current Docker setup is ready for local production-style demonstration. A cloud deployment can be extended using:

- AWS EC2 or ECS for backend/frontend containers
- Amazon RDS PostgreSQL for managed database
- S3 for evidence image storage
- Secrets Manager or Parameter Store for credentials
- CloudWatch for logs and monitoring
- HTTPS via reverse proxy or load balancer

See [AWS deployment architecture](docs/AWS_DEPLOYMENT.md) for the planned cloud design.

## Documentation

- [Security and privacy](docs/SECURITY.md)
- [Dataset and evaluation](docs/DATASET_AND_EVALUATION.md)
- [AWS deployment architecture](docs/AWS_DEPLOYMENT.md)
- [Industry project report and interview summary](docs/PROJECT_REPORT.md)
- [Beginner project map](docs/BEGINNER_PROJECT_MAP.md)
- [Demonstration guide](docs/DEMO_GUIDE.md)
- [Verification report](docs/VERIFICATION_REPORT.md)
- [Migration operations](backend/migrations/README.md)
