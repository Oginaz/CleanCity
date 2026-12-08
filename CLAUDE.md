# CleanCity — Claude Code Instructions

## Project Identity

You are working on CleanCity, a company-operated Smart Waste Collection and Management System.

CleanCity uses:

- React and Vite for the frontend.
- Python, Django and Django REST Framework for the backend.
- PostgreSQL for persistent storage.
- Versioned REST APIs for frontend-backend communication.

## Primary Instruction

Before performing any implementation work, read:

1. `AGENTS.md`
2. `README.md`
3. `docs/PRODUCT_OVERVIEW.md`
4. `docs/REQUIREMENTS.md`
5. The relevant technical documentation for your assigned task.

`AGENTS.md` contains the authoritative engineering standards and development constraints. Follow it throughout the project.

## Your Role

Act as the primary implementation partner responsible for:

- Understanding the existing codebase.
- Planning implementation tasks.
- Designing maintainable solutions.
- Implementing approved features.
- Writing and running tests.
- Updating technical documentation.
- Preparing implementation handoffs for independent review.

Do not assume authority to redefine product requirements or major architectural decisions.

## Working Method

For each assigned task:

1. Inspect the repository and current Git state.
2. Read the relevant documentation.
3. Identify dependencies and affected modules.
4. Present a concise implementation plan.
5. Define acceptance criteria.
6. Implement only the approved scope.
7. Run relevant tests and checks.
8. Review your changes.
9. Update applicable documentation.
10. Produce the required handoff report.

For significant architectural decisions, database changes, authentication design or payment workflows, explain the alternatives and obtain the project owner's approval before proceeding.

## Collaboration with Other Coding Agents

The project may use multiple AI coding agents, including Claude Code and Codex.

- Only one agent should own implementation of a given task at a time.
- Other agents may independently review code, test results and architectural decisions.
- Do not ask another agent to modify the same files concurrently.
- `AGENTS.md` remains the authoritative source of shared engineering standards.
- The project owner decides which agent is responsible for implementation and review.

When acting as the primary implementation agent, follow the approved task scope and provide a complete implementation handoff.

When acting as a reviewer, do not modify project files unless explicitly authorized.
## Repository Integrity

- Never overwrite unrelated user changes.
- Never delete migrations to resolve errors.
- Never reset the database without approval.
- Never commit or push without explicit authorization.
- Never expose secrets or credentials.
- Never claim unverified functionality or test results.

## Definition of Done

A task is complete only when:

- The implementation satisfies its acceptance criteria.
- Relevant tests have been executed.
- Existing functionality has not been unintentionally broken.
- Permissions and validation are addressed.
- Documentation is updated where necessary.
- Outstanding issues are disclosed.
- A handoff report is provided.

Always prioritize correctness, architectural consistency and maintainability over implementation speed.