# Public / Pro Boundary

Use this boundary before every release.

## Public Core

Public code can include:

- deterministic CLI utilities
- fixture-based examples
- local-only reports
- generic safety rules
- tests and CI checks
- redaction helpers

Public code must not require:

- private account access
- customer message history
- raw agent memory
- auth tokens
- external sends
- site-specific runtime patches

## Sponsor Pro

Pro code can include:

- advanced report analyzers
- dashboards
- adapter templates
- CI workflows
- team policy templates
- commercial deployment notes

Pro code still must not include:

- customer secrets
- private message bodies
- hardcoded account IDs
- private paths from real customer systems
- irreversible actions by default

## Services

Audit services can discuss customer-specific risks in private deliverables, but
public marketing must use redacted patterns and synthetic examples.

