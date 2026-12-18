# Zero-Trust DevSecOps Pipeline

A minimal Flask service used to demonstrate a **security-gated CI/CD pipeline**:
every pull request and push to `main` is automatically checked for leaked
secrets, insecure code patterns, Dockerfile misconfigurations, and container
vulnerabilities before anything is considered deployable.

This repo is intentionally small — the point isn't the app, it's the
pipeline wrapped around it.

## What the Pipeline Checks

| Stage | Tool | Purpose |
|---|---|---|
| Secret scanning | [Gitleaks](https://github.com/gitleaks/gitleaks) | Blocks commits containing API keys, tokens, or credentials |
| SAST | [Semgrep](https://semgrep.dev/) | Flags insecure code patterns (security-audit, Python, Flask rulesets) |
| Dockerfile lint | [Hadolint](https://github.com/hadolint/hadolint) | Catches Dockerfile anti-patterns (running as root, missing pinned versions, etc.) |
| Container & SBOM scan | [Trivy](https://github.com/aquasecurity/trivy) | Scans the built image for CRITICAL/HIGH CVEs and generates a CycloneDX SBOM |

All four run as separate GitHub Actions jobs on every PR, so a failing
security gate blocks the merge — this is "shifting security left" in
practice, not just in a resume bullet.

## Security Hardening in the App Itself

- **Non-root container user** — the final image drops to an unprivileged
  `appuser` with no shell and no home directory before running the app.
- **Multi-stage build** — build-time dependencies never ship in the final
  image, keeping the attack surface and image size down.
- **No hardcoded secrets** — configuration comes from environment
  variables; in a real deployment these would be injected from AWS
  Secrets Manager / SSM Parameter Store, never committed to git.
- **Debug mode is explicit and off by default** (`FLASK_DEBUG=false`),
  controlled by an env var so it can't silently ship "on."
- **Runs under Gunicorn**, not Flask's built-in development server.
- **Container healthcheck** wired to a dedicated `/healthz` endpoint.

## Project Structure
```text
zero-trust-devsecops-pipeline/
├── .github/workflows/security-pipeline.yml   # Gitleaks, Semgrep, Hadolint, Trivy
├── app/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile                            # Multi-stage, non-root, healthcheck
└── README.md
```

## Running Locally

```bash
cd app
docker build -t zero-trust-devsecops-pipeline .
docker run -p 5000:5000 zero-trust-devsecops-pipeline
curl http://localhost:5000/
curl http://localhost:5000/healthz
```

## Next Steps (Roadmap)

- Replace the static `GITHUB_TOKEN` auth in CI with **GitHub Actions OIDC**
  for any step that needs to push to AWS/ECR, eliminating long-lived

  
[![Zero-Trust DevSecOps Pipeline](https://github.com/rahulgaonkar40/zero-trust-devsecops-pipeline/actions/workflows/security-pipeline.yml/badge.svg)](https://github.com/rahulgaonkar40/zero-trust-devsecops-pipeline/actions/workflows/security-pipeline.yml)

  cloud credentials from the pipeline entirely.
- Add a Kubernetes manifest with Pod Security Standards and a
  `securityContext` (non-root, read-only root filesystem, dropped
  capabilities) once this is deployed to EKS.
- Add Checkov scanning for the eventual Terraform/K8s manifests deploying
  this service.
