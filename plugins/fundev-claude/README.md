# Fundev Claude Plugin

This is an optional repo-local Claude Code plugin enhancement.

Primary Claude integration surfaces remain:

- `CLAUDE.md`
- `.claude/CLAUDE.md` (compatibility mirror)
- `.claude/skills/fundev/SKILL.md`
- `~/.claude/CLAUDE.md`
- `~/.claude/skills/fundev/SKILL.md`

Compatibility enhancement surfaces remain available:

- `.claude/commands/fundev.md`
This plugin enhancement adds a repo-local Claude plugin surface through:

- `.claude-plugin/marketplace.json`
- `plugins/fundev-claude/.claude-plugin/plugin.json`
- `plugins/fundev-claude/commands/fundev.md`
- `plugins/fundev-claude/skills/fundev/SKILL.md`

## Fundev System Flow Contract
- FUNDEV_FLOW_CONTRACT_V1
- PHASE_CHAIN: research>docs>docs_confirm>spec>frontend>preview_confirm>backend>quality>delivery
- DOC_CONFIRM_GATE: required
- PREVIEW_CONFIRM_GATE: required
- HOST_PARITY: required
