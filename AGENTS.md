# Codex project instructions

For complex coding tasks, use the `astra-orchestrator` skill when its trigger conditions match.

The root agent owns architecture, decomposition, integration, and final verification.
Prefer specialized subagents for bounded exploration, implementation, testing, review, and technical research.

Do not delegate trivial work merely for parallelism.
Do not let multiple implementation agents edit the same files without explicit ownership boundaries.
User instructions always take precedence over this orchestration policy.

## Maintaining this installer

Only in the installer source tree, where both `.codex/config.plus.toml` and
`reports/README.md` are present, save substantive investigations and test
reports in Polish under `reports/YYYY-MM-DD/`. Follow `reports/README.md` for
the index and privacy checks. This rule does not apply to installed projects.
