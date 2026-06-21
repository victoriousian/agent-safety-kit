# GitHub Setup Checklist

This checklist starts only after the owner chooses the final organization and
repository names.

## Public Repository

Suggested name: `agent-safety-kit`

1. Create or choose a GitHub organization.
2. Create a public repository named `agent-safety-kit`.
3. Add the remote locally.
4. Push `main`.
5. Confirm GitHub Actions passes.
6. Add repository topics:
   - `ai-agents`
   - `agent-safety`
   - `cli`
   - `local-first`
   - `rollback`
   - `developer-tools`

## Sponsors

1. Enable GitHub Sponsors for the owner or organization.
2. Complete required billing, payout, tax, and identity steps in GitHub UI.
3. Create tiers from `docs/sponsor-tiers.md`.
4. Fill `.github/FUNDING.yml` with the final sponsor handle.

## Private Pro Repository

Suggested name: `agent-safety-kit-pro`

1. Create an organization-owned private repository.
2. Push the local pro skeleton.
3. Connect the Pro and Team sponsor tiers to private repository access.
4. Confirm sponsor cancellation removes access.

## Publish Boundary

Do not publish before:

- tests pass
- leak scan passes
- generated `reports/` are ignored
- public/pro license boundary is reviewed
- launch post and audit offer are ready

