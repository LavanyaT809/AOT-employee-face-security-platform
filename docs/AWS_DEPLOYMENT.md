# AWS deployment architecture

The repository is deployable locally with Docker Compose. The production AWS target
below is an architecture plan; creating these resources requires account access and
incurs charges.

```mermaid
flowchart TB
    User["Security staff browser"] -->|"HTTPS"| ALB["Application Load Balancer + ACM"]
    ALB --> Web["Nginx/React on ECS"]
    ALB --> API["FastAPI ML service on ECS or EC2"]
    ECR["Amazon ECR"] --> Web
    ECR --> API
    API --> RDS[("RDS PostgreSQL")]
    API --> S3[("S3 encrypted evidence")]
    API --> SQS["SQS alert queue"]
    SQS --> SES["SES owner email"]
    API --> Secrets["Secrets Manager"]
    API --> Logs["CloudWatch logs/alarms"]
    S3 --> Lifecycle["Retention lifecycle rules"]
```

## Service choices

- **ECR:** private registry for the two Docker images.
- **ECS Fargate:** managed containers for predictable CPU inference. EC2 is an option
  when GPU inference or custom hardware is required.
- **RDS PostgreSQL:** Multi-AZ-capable transactional employee/event database.
- **S3:** encrypted evidence with private access, lifecycle retention, and versioning.
- **SQS + SES:** durable alert jobs, retry/dead-letter handling, and owner email delivery.
- **Secrets Manager:** JWT, PostgreSQL, and service secrets injected at runtime.
- **ALB + ACM:** HTTPS routing and health checks (`/health`, `/ready`).
- **CloudWatch:** structured application logs, latency/error alarms, and audit exports.

## Required production adaptation

The current container uses persistent Docker volumes for face/evidence files. Before
multi-instance ECS deployment, replace those volumes with a private S3 storage adapter
or EFS, and replace the in-process SMTP worker with SQS and SES. Do not claim the current
repository is already using these AWS services: it is cloud-ready and documents the
adaptation, but no AWS resources are provisioned yet.

## Deployment sequence

1. Create a non-production AWS account/region and budget alert.
2. Provision VPC, private subnets, RDS, S3, Secrets Manager, ECR, ECS, and ALB through
   reviewed infrastructure-as-code.
3. Build images in CI, scan them, push immutable tags to ECR, and run migrations as a
   one-off release task.
4. Deploy backend and frontend services with least-privilege IAM roles.
5. Verify TLS, backup restoration, alarms, retention, liveness, FAR/FRR, and rollback.

Never place AWS access keys in `.env`, Docker images, GitHub source, or screenshots.
Use short-lived federated credentials or GitHub Actions OIDC.
