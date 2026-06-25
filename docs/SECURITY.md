# Security and privacy controls

## Implemented

- Argon2 password hashes; no plaintext passwords
- Short-lived signed JWT access tokens
- Admin, operator, and auditor roles
- Audit records for login and state-changing operations
- Explicit biometric-consent timestamp/reference
- Protected evidence endpoints and path traversal prevention
- Upload type/size validation and SHA-256 duplicate detection
- Face quality checks, FaceNet embeddings, and MiniFASNet passive anti-spoofing
- Biometric purge endpoint and soft employee deactivation
- Restricted CORS, security headers, no-store responses, and environment secrets

## Operational requirements

- Terminate TLS at the load balancer/reverse proxy.
- Store production secrets in AWS Secrets Manager or an equivalent vault.
- Encrypt database, object storage, snapshots, and backups at rest.
- Enable PostgreSQL/S3 backups with tested restoration procedures.
- Set a documented biometric/evidence retention period.
- Review new/spoof events promptly and rotate administrator credentials.
- Do not expose development OpenAPI or debug services publicly.

## Limitations

Passive RGB anti-spoofing can reduce simple print/screen attacks but is not infallible.
High-security sites should add active challenges, depth/IR cameras, badge verification,
or a second authentication factor. This prototype does not claim ISO certification,
legal compliance, or a production accuracy guarantee without an organizational audit.

Report suspected vulnerabilities privately to the project maintainer. Do not include
real employee images, tokens, database files, or credentials in issue reports.
