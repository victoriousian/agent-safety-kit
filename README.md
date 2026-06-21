# Agent Safety Kit

Practical safety and continuity tools for local AI-agent operators.

Agent Safety Kit is a small CLI toolkit for people running coding agents,
personal agents, or autonomous workflows on their own machines. It focuses on
boring but valuable guardrails: reversible file actions, pre-install skill
intake, and session checkpoints before long-running agent work.

The public core is intentionally local-first:

- no external sends by default
- no secret values in reports
- no runtime mutation unless a command explicitly performs a local file action
- JSON reports suitable for CI, cron, or human review

## Free Core

### File Guardian Lite

Wrap risky file operations with an action log, snapshots, and rollback metadata.

```bash
askit file write ./scratch/example.txt "hello" --reason "demo"
askit file delete ./scratch/example.txt --reason "demo delete"
askit file rollback ACTION_ID --reason "undo demo"
```

### Skill Intake Gate

Classify community agent skills before installing them.

```bash
askit skill-intake examples/skills.json --out reports/skill-intake.json
```

Decisions:

- `safe-to-review`
- `needs-approval`
- `audit-before-use`
- `blocked`

### Session Watchdog

Create a compact checkpoint before long-running work, model context pressure, or
handoffs.

```bash
askit checkpoint --config examples/session-watchdog.json --out reports/checkpoint.json
```

## Pro Pack

The private sponsor pack is designed for teams and power users who want more
automation without exposing their private agent system.

- Context Pulse Lite
- TaskFlow Audit
- Memory Hygiene Probe
- dashboard templates
- CI examples
- adapter templates

See [docs/pricing.md](docs/pricing.md) and [pro/README.md](pro/README.md).

## Install From Source

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
askit --help
```

## Test

```bash
python -m unittest discover -s tests
```

## License

The public core is Apache-2.0. Pro modules, templates, and private adapters are
distributed under a separate commercial license.

