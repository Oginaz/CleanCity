# CleanCity — Agent Instructions

## 1. Project Context

You are contributing to CleanCity, a company-operated Smart Waste Collection and Management System.

CleanCity is designed to digitize waste collection services, customer management, scheduling, collection operations, billing, payments, communications and operational reporting.

The project uses a decoupled, API-first architecture:

- Frontend: React and Vite.
- Backend: Python, Django and Django REST Framework.
- Database: PostgreSQL.
- API communication: REST and JSON.
- Version control: Git.

Read the following documents before implementing features:

1. `README.md`
2. `docs/PRODUCT_OVERVIEW.md`
3. `docs/REQUIREMENTS.md`
4. Relevant technical documentation under `docs/`.

## 2. Product and Business Rules

The following decisions are established and must not be changed without the project owner's approval.

### Operating Model
- CleanCity operates its own waste collection services.
- The company manages its own collection personnel, teams and vehicles.
- Operations managers coordinate internal collection activities.
- Independent collection-provider marketplaces are outside the initial scope.

### Location Management
- Support manually entered addresses.
- Support GPS coordinates.
- Support map-based location selection.
- Associate collection locations with service areas.
- Validate service availability against supported geographical areas.

### Pricing
Support a configurable mixed pricing model:
- Fixed service pricing.
- Quantity-based pricing.
- Recurring subscriptions.

Pricing calculations must preserve the applied pricing details for historical invoices.

### User Roles
The initial user roles are:
- System Administrator.
- Operations Manager.
- Resident.
- Business / Organization.
- Waste Collector.

Do not introduce additional primary roles without documenting and obtaining approval for the change.

## 3. Development Responsibilities

Agents must:

1. Inspect the existing repository before making changes.
2. Understand the existing implementation before proposing replacements.
3. Follow the documented architecture and requirements.
4. Prefer small, focused and reviewable changes.
5. Explain the proposed implementation before significant architectural modifications.
6. Write or update tests for implemented functionality.
7. Update relevant technical documentation.
8. Report incomplete work and known limitations honestly.

Do not assume that an empty file or application should be completely replaced without inspecting it.

## 4. Backend Engineering Standards

- Use Django and Django REST Framework.
- Maintain modular Django application boundaries.
- Keep business logic out of views where practical.
- Use serializers for API validation and representation.
- Use explicit permissions and authorization checks.
- Validate all user-supplied data on the backend.
- Use database constraints where appropriate.
- Use transactions for operations requiring atomicity.
- Use decimal arithmetic for financial calculations.
- Use timezone-aware datetimes.
- Implement pagination for potentially large collections.
- Avoid unnecessary database queries.
- Document important model relationships and business rules.

### Django Application Responsibilities

- `apps.accounts`: Authentication, user profiles, roles and permissions.
- `apps.locations`: Addresses, coordinates and service areas.
- `apps.waste`: Waste categories and service definitions.
- `apps.collection_management`: Collection requests and schedules.
- `apps.operations`: Teams, vehicles, assignments and routes.
- `apps.billing`: Pricing, invoices and payment records.
- `apps.communications`: Notifications and communication.
- `apps.feedback`: Complaints and customer feedback.
- `apps.analytics`: Operational reporting and statistics.

Do not place unrelated business logic into a convenient but incorrect application.

### Authentication and Authorization

- Use a custom Django user model established before initial migrations.
- Never change the configured user model casually after migrations.
- Enforce authorization on the backend.
- Never rely solely on frontend route protection or hidden controls.
- Ensure users cannot access another customer's private records without authorization.

### Financial and Payment Integrity

- Never use floating-point values for monetary calculations.
- Preserve invoice line items, pricing rules and applied amounts.
- Verify payment provider callbacks on the backend.
- Make payment processing idempotent.
- Do not treat frontend payment redirects as proof of payment.
- Record payment attempts, confirmations and reconciliation outcomes.

### Collection Lifecycle

Use centralized transition rules for collection status changes.

Agents must not allow arbitrary status updates through generic model or API operations.

Record the responsible actor, timestamp and relevant reason for important transitions.

## 5. Frontend Engineering Standards

- Use React functional components and hooks.
- Use reusable components and layouts.
- Keep API communication in dedicated service modules.
- Separate presentation from business and data-fetching logic.
- Use React Router for navigation.
- Use Axios or the established HTTP client configuration.
- Provide meaningful loading, error, empty and success states.
- Validate forms and display useful error messages.
- Design responsive interfaces.
- Follow the established ESLint configuration.
- Avoid unnecessary dependencies and duplicate functionality.

### Role-Based Interfaces

Provide appropriate user experiences for the established roles.

However, frontend role-based rendering is only a usability measure. Backend authorization remains authoritative.

## 6. API Standards

- Use a versioned API namespace, initially `/api/v1/`.
- Use appropriate HTTP methods and status codes.
- Use consistent response and validation conventions.
- Validate request data on the server.
- Apply permissions to protected endpoints.
- Use pagination and filtering where appropriate.
- Document API changes.
- Avoid exposing internal implementation details or sensitive information.

## 7. Database and Migration Rules

- Inspect existing models and migrations before modifying them.
- Do not delete migrations to resolve migration problems.
- Do not reset or drop the database without explicit approval.
- Do not run destructive database commands without explaining their consequences.
- Design model relationships before implementing dependent modules.
- Consider deletion policies and data retention.
- Ensure money, timestamps and status fields use appropriate data types.

### Initial Migration Rule

The custom user model must be designed and configured before the first database migration.
The project owner has approved the initial backend architecture and database design decisions documented for CleanCity.
Before creating or applying migrations, agents must:

1. Inspect the existing database configuration and migration history.
2. Verify that the custom user model and its dependencies are correctly configured.
3. Confirm that the actual implementation remains consistent with the approved database design.
4. Identify any migration risks or conflicts.

Agents may proceed with initial migrations when these conditions are satisfied.

If existing migrations, database state or architectural inconsistencies create a risk of data loss or require changing the approved design, stop and obtain the project owner's approval.

## 8. Security Rules

- Never commit credentials, API keys, tokens or private configuration.
- Never expose secrets in frontend environment variables.
- Do not weaken authentication or authorization to make tests pass.
- Avoid logging sensitive personal or payment information.
- Validate uploaded files and restrict file types and sizes.
- Use environment-based configuration.
- Report security weaknesses discovered during development.

## 9. Testing and Quality Assurance

For every feature:

1. Test normal operation.
2. Test invalid input.
3. Test unauthorized access.
4. Test relevant boundary conditions.
5. Test important business rules.
6. Run the relevant automated test suite.
7. Report actual test results.

Do not claim a feature works merely because the code was generated.

## 10. Git and Change Management

- Inspect the current branch and working tree before editing.
- Never overwrite unrelated uncommitted changes.
- Do not commit or push unless explicitly requested.
- Do not force-push.
- Do not rewrite Git history.
- Keep changes focused on the assigned task.
- Avoid modifying files owned by another active agent.
- Report files changed and any migrations created.

## 11. Agent Collaboration

The project owner is the final decision-maker.

When multiple agents are used:

- Assign one implementation owner per feature.
- Use the second agent for independent review and testing.
- Avoid concurrent modifications to the same files.
- Treat Git as the source of truth.
- Resolve conflicting suggestions through the project owner.
- Do not let agents independently redefine product requirements.

An agent performing a review should report findings before modifying implementation files.

## 12. Documentation Requirements

Update documentation whenever a change affects:

- Product requirements.
- Architecture.
- Database relationships.
- API contracts.
- Security assumptions.
- Operational workflows.
- Development decisions.

Record significant decisions and unresolved issues in `docs/DEVELOPMENT_TRAJECTORY.md`.

Do not duplicate large sections of documentation across multiple files.

## 13. Required Task Workflow

Before implementation:

1. Inspect the relevant code and documentation.
2. Check Git status.
3. Identify dependencies and affected modules.
4. Explain the intended approach.
5. Define acceptance criteria.
6. Identify risks and unresolved decisions.

During implementation:

1. Make focused changes.
2. Preserve existing functionality.
3. Add or update tests.
4. Keep architecture and documentation consistent.

After implementation:

1. Run relevant tests and checks.
2. Review the complete diff.
3. Document outstanding limitations.
4. Provide a clear handoff report.

## 14. Required Handoff Format

Every completed task must end with:

### Task
What was requested?

### Implementation
What was implemented?

### Files Changed
Which files were added, modified or removed?

### Database Changes
Were models or migrations introduced?

### API Changes
Were endpoints or response contracts changed?

### Tests
Which tests and checks were executed, and what were the actual results?

### Security and Permissions
Were authorization and data-protection considerations addressed?

### Outstanding Issues
What remains incomplete or requires attention?

### Documentation
Which documentation files were updated?

### Recommended Next Step
What should be implemented or reviewed next?

## 15. Final Instruction

Do not independently expand the project scope, change established business decisions, introduce unnecessary infrastructure or implement speculative features.

Prioritize correctness, maintainability, security, traceability and incremental delivery.

The goal is to build a coherent, tested and maintainable software system, not simply to generate code quickly.