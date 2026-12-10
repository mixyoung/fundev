# Fundev Spec-Driven Development

This project uses Fundev's Spec-Driven Development (SDD) workflow.

## Workflow

1. **Propose**: Create a change proposal with `fundev spec propose <id>`
2. **Review**: Review the generated specs and tasks
3. **Implement**: Work through the tasks with AI assistance
4. **Archive**: Archive the change with `fundev spec archive <id>`

## Directory Structure

```
.fundev/
├── specs/          # Current specifications (source of truth)
├── changes/        # Proposed changes (proposals + tasks + deltas)
└── archive/        # Archived changes
```

## Commands

- `fundev spec list` - List all changes
- `fundev spec show <id>` - Show change details
- `fundev spec propose <id>` - Create new change proposal
- `fundev spec apply <id>` - Start implementing a change
- `fundev spec archive <id>` - Archive completed change

## AI Integration

When working with AI coding assistants, reference the change:

"Please help me implement change `add-user-auth`. The tasks are in `.fundev/changes/add-user-auth/tasks.md` and the specs are in `.fundev/changes/add-user-auth/specs/`."
