# Dataset and evaluation policy

## Two different collections

The employee gallery and evaluation dataset are not interchangeable.

1. **Employee enrollment gallery:** 5–10 consented images for each person who is
   actually authorized in the demonstration. Capture frontal, slight left/right,
   different lighting, glasses where applicable, and normal expression changes.
2. **Evaluation dataset:** consented test data or a properly licensed public
   face-verification dataset. It measures performance and must never be described
   as a company employee database unless the company genuinely supplied it.

Do not scrape random online faces. Consent, identity labels, usage rights, image
provenance, duplicate leakage, and demographic balance cannot be established.

## Collection protocol

- Obtain written consent and record its reference during employee creation.
- Use one face per enrollment image.
- Do not commit biometric files to Git.
- Keep identities separated: `dataset/<identity>/*.jpg`.
- Reserve query images that are not used as enrollment references.
- Record camera, lighting, date, and relevant conditions separately.
- Purge samples when consent is withdrawn or the retention period ends.

## Metrics

- **FAR (False Acceptance Rate):** unauthorized comparisons accepted as employees.
- **FRR (False Rejection Rate):** genuine employee comparisons rejected.
- **Accuracy:** correct genuine and impostor decisions over all comparisons.
- **Latency:** end-to-end milliseconds per frame on the target hardware.

Run the evaluator and retain the resulting JSON with the project report. The default
`0.70` cosine-similarity threshold is an initial setting, not a universal guarantee;
replace it with the measured operating threshold for the target environment.

## Resume/interview wording

Use: “The sponsor supplied the problem statement and operational requirements. Real
employee biometric data was unavailable for privacy reasons, so I designed a secure
enrollment workflow and evaluated the prototype on consented/licensed test data.”
