# Sample Agent Safety Audit Report

This sample uses synthetic data. Do not paste customer secrets, raw private
messages, or account identifiers into public examples.

## Summary

Overall status: warn

The reviewed agent workflow has useful safety intent, but it allows file
mutation and tool installation without enough pre-action evidence. The highest
value fixes are reversible file actions, explicit skill intake, and a handoff
checkpoint before long-running tasks.

## Findings

### High: File Mutation Without Rollback

The workflow can write or delete files directly. Add snapshot-backed wrappers
for delete, move, and overwrite operations.

Recommended fix:

- use File Guardian Lite for destructive operations
- keep action IDs in the task log
- test rollback on a temporary fixture before applying to real work

### Medium: Community Skill Installed Without Risk Classification

The workflow records a skill source URL but does not classify private-data,
credential, external-action, or system-control risk before installation.

Recommended fix:

- run Skill Intake Gate on every candidate
- block credential/external-action tools by default
- require explicit approval for private-data readers

### Medium: Missing Long-Task Checkpoint

The agent starts long-running work without writing a compact checkpoint. If the
session is interrupted, the next run may not know which files, reports, and
assumptions matter.

Recommended fix:

- run Session Watchdog before long tasks
- include artifacts, reports, and next-read order
- keep generated checkpoints out of git unless they are intentionally sanitized

### Low: Report Redaction Not Verified In CI

Reports claim not to include secrets, but CI does not check generated fixtures.

Recommended fix:

- add CI commands that generate reports from fixtures
- scan generated JSON for secret-like markers
- fail PRs that introduce private paths or account IDs

## 7-Day Fix Plan

1. Add reversible file wrappers for delete/move/write.
2. Add skill intake fixture and CI check.
3. Add checkpoint fixture and CI check.
4. Add a redaction scan to release checklist.
5. Re-run audit after the first patch set.

