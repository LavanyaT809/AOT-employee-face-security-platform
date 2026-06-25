# Project map in simple language

## What happens when you register an employee?

1. An administrator logs in.
2. They enter the employee code, name, department, and consent reference.
3. They upload 5–10 clear images of that employee.
4. The backend rejects bad, duplicate, or multiple-face images.
5. MiniFASNet checks whether the input appears live.
6. TensorFlow FaceNet converts each face into 512 numbers called an embedding.
7. The image information and embedding are linked to the employee in the database.

## What happens during detection?

1. The operator starts monitoring; the browser sends one camera frame to FastAPI every
   four seconds with the login token and camera location.
2. OpenCV finds the face.
3. MiniFASNet checks for a photo/screen spoof.
4. FaceNet generates a new 512-number embedding.
5. scikit-learn finds the closest employee embedding using cosine similarity.
6. At or above the configured threshold, the person is recognized. Below it, the
   person becomes an unknown/intruder event.
7. The database stores the result, timestamp, location, evidence path, and notification
   state; the dashboard refreshes its history/charts.
8. For an unknown live person or spoof attempt, a background worker emails the owner
   the photo and retries failures. The camera request does not wait for email.

## Why each technology exists

| Technology | Simple purpose |
|---|---|
| React + Mantine | Dashboard visible to the user |
| FastAPI | Connects the website, ML, and database |
| SQLite/PostgreSQL | Remembers employees and events |
| OpenCV | Camera/image processing and face crop |
| MiniFASNet | Passive photo/screen attack signal |
| TensorFlow FaceNet | Turns faces into meaningful numbers |
| scikit-learn | Finds the most similar employee |
| JWT + Argon2 | Login tokens and secure password hashes |
| SMTP locally / SES + SQS on AWS | Owner alert delivery and reliable cloud retries |
| Docker | Runs the same setup on another machine/cloud |
| AWS design | Production hosting, database, evidence, secrets, and monitoring |

## What is actually finished?

The frontend, backend, database, authentication, enrollment, ML embedding, matching,
liveness, events, analytics, review workflow, tests, migrations, and local execution
are implemented and tested. Docker files exist but cannot be run on this computer
until Docker Desktop is installed. AWS resources are designed but not provisioned.

Real FAR/FRR/accuracy figures require a consented or licensed multi-person evaluation
dataset. Do not invent these values.
