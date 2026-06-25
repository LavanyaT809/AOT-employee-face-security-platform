# Demonstration guide

## Prepare once

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_local.ps1
```

Choose a strong administrator password when prompted. Then start both services:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_demo.ps1
```

Open `http://127.0.0.1:5173/login` and allow camera access.

Owner email alerts are optional. To demonstrate them, put the SMTP username, an app
password, and recipient address in your private `.env`; never commit or show that file.
Without these values, intrusion evidence and timestamps are still stored in SQL and
the dashboard marks the alert as `disabled`.

## Suggested 8-minute demonstration

1. **Login:** explain Argon2 hashes, JWT, and roles.
2. **Register employee:** enter consented metadata and show that consent is mandatory.
3. **Enroll faces:** upload/capture several images; show quality and liveness scores.
4. **Recognize:** enter a camera location, start continuous monitoring, and show the
   enrolled employee's similarity plus stored event.
5. **Unknown person:** use a different consenting person and show the intrusion modal,
   stored photo/time/location, and owner-alert status.
6. **Spoof test:** present a phone/printed image and explain that passive liveness is a
   risk signal, not a guarantee.
7. **Review:** open Event History, inspect evidence, add notes, and resolve the event.
8. **Analytics/security:** show charts, RBAC, audit logs, purge, tests, Docker, and AWS
   architecture.

## Safe claims

- Say “industry-sponsored proof of concept,” not “certified production deployment.”
- Say “designed for company employee enrollment,” not “company supplied biometric data.”
- State measured accuracy only after running the evaluation CLI.
- Explain that RGB anti-spoofing should be supplemented by depth/IR or MFA for a
  high-security deployment.
