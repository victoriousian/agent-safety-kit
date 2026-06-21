# Agent Safety Audit

Launch offer: USD 299 for the first 3-5 customers.

Agent Safety Audit is a practical review for people already running coding
agents, local AI agents, or automation workflows that can edit files, install
tools, read private context, or continue work across sessions.

## What Gets Reviewed

- unsafe community skill metadata
- secret-like values in reports, logs, examples, and configs
- destructive file actions without snapshot or rollback
- missing session checkpoint or handoff artifacts
- unclear autonomy and approval boundaries
- CI gaps around generated agent reports
- private-data access patterns that need explicit approval

## Deliverables

- short risk report
- prioritized fix plan
- redacted examples where possible
- recommended policy/checklist changes
- one follow-up review of the first patch set

## What Is Not Included

- legal compliance review
- incident response
- credential rotation
- writing customer-specific account settings
- direct access to production secrets

## Intake Questions

1. What agent tools or frameworks are you using?
2. Which repositories or workflows can the agent edit?
3. Can the agent send messages, create issues, push code, or modify accounts?
4. What private data sources can it read?
5. What failure are you most worried about?

## Outreach CTA

If your agent can edit files, run tools, or install plugins, I can review the
setup for avoidable safety gaps before you give it more autonomy.

