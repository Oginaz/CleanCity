# CleanCity — System Requirements

## 1. Purpose

This document defines the functional and non-functional requirements for CleanCity. It establishes the expected system behaviour and provides a reference for implementation, testing and acceptance.

## 2. Functional Requirements

### FR-01: User Management and Authentication
- The system shall support customer and staff registration.
- The system shall support secure login and logout.
- The system shall support password reset and account recovery.
- The system shall maintain user profiles.
- The system shall support role-based access control.
- The system shall restrict protected operations according to user permissions.
- The system shall maintain account activation and deactivation capabilities.

### FR-02: Customer Management
- The system shall support resident and business customer profiles.
- Customers shall be able to maintain their contact information.
- Customers shall be able to register multiple collection locations.
- Customers shall be able to view their collection and payment history.

### FR-03: Location Management
- The system shall support manually entered addresses.
- The system shall support latitude and longitude coordinates.
- Customers shall be able to select or adjust collection points on a map.
- The system shall associate collection locations with service areas.
- The system shall validate whether a location is within a supported service area.
- The system shall support additional collection instructions.

### FR-04: Waste and Service Management
- Administrators shall manage waste categories.
- Administrators shall configure collection services.
- Services shall define supported waste types and relevant collection requirements.
- The system shall support service availability configuration.
- Waste categories shall support relevant units of measurement.

### FR-05: Collection Request Management
- Customers shall submit collection requests.
- Requests shall reference a customer, collection location and selected service.
- Requests shall support one-time collection.
- The system shall support recurring collection requirements.
- Customers shall view request status and history.
- Authorized staff shall review, approve, reject or cancel requests.
- The system shall prevent invalid collection status transitions.
- Changes to request status shall be recorded with the responsible user and timestamp.

### FR-06: Scheduling and Operations
- Operations managers shall create and manage collection schedules.
- Operations managers shall assign available teams and vehicles.
- The system shall prevent conflicting assignments where applicable.
- The system shall provide collectors with their assigned tasks.
- Collectors shall update task progress.
- The system shall record unsuccessful collections and operational exceptions.
- Authorized staff shall be able to reassign tasks subject to operational rules.

### FR-07: Collection Execution
- Collectors shall view collection details and locations.
- Collectors shall mark assigned tasks as in progress.
- Collectors shall record collection completion or failure.
- The system shall capture completion timestamps.
- The system shall support collection evidence, such as photographs, where required.
- The system shall record collected quantities where applicable.

### FR-08: Pricing and Billing
- Administrators shall configure fixed service prices.
- The system shall support quantity-based pricing.
- The system shall support subscription-based pricing.
- Pricing rules shall support effective dates and historical records.
- The system shall calculate charges using the applicable pricing configuration.
- The system shall generate invoices.
- Customers shall access their invoices and payment history.
- The system shall maintain outstanding and settled invoice balances.

### FR-09: Payment Management
- The system shall record payment attempts and confirmed transactions.
- The system shall support integration with M-Pesa Daraja.
- Payment confirmation shall be performed by the backend using verified provider responses.
- The system shall prevent duplicate payment processing.
- Payment records shall be associated with their relevant invoices.
- The system shall support reconciliation of payment transactions.

### FR-10: Communications
- The system shall provide in-app notifications.
- The system shall support collection request confirmations.
- The system shall notify customers about relevant scheduling and collection status changes.
- The system shall support payment-related notifications.
- The architecture shall allow future email and SMS integration.

### FR-11: Complaints and Feedback
- Customers shall submit complaints and service feedback.
- Authorized staff shall review and manage complaints.
- The system shall record complaint status and resolution details.
- Customers shall be able to view complaint progress.

### FR-12: Analytics and Reporting
- Authorized users shall access reports according to their roles.
- The system shall provide collection request statistics.
- The system shall report completed, pending and unsuccessful collections.
- The system shall provide operational performance information.
- The system shall support financial reporting.
- The system shall provide waste collection and recovery statistics.

### FR-13: Waste Recovery
- Authorized staff shall record recovered or recyclable waste quantities.
- Recovery records shall reference relevant waste categories and collection activities where appropriate.
- The system shall support reporting on recyclable and recovered waste.

### FR-14: Administration and Audit
- Administrators shall manage platform configuration.
- The system shall record important security and operational events.
- Sensitive actions shall be attributable to authorized users.
- The system shall restrict administrative functions to authorized personnel.

## 3. Non-Functional Requirements

### NFR-01: Security
- Passwords shall be securely hashed.
- Authentication and authorization shall be enforced by the backend.
- Sensitive credentials shall be stored outside source control.
- APIs shall validate and authorize incoming requests.
- Payment callbacks shall be verified and processed safely.
- Sensitive operations shall be auditable.

### NFR-02: Performance
- APIs should return responses within reasonable time under expected operating conditions.
- Database queries should be designed to avoid unnecessary retrieval and excessive query counts.
- Large datasets should use pagination.
- Expensive reporting operations should not unnecessarily block ordinary application requests.

### NFR-03: Reliability and Data Integrity
- Financial calculations shall use decimal arithmetic.
- Important operations shall use appropriate database transactions.
- Duplicate payment processing shall be prevented.
- Collection status changes shall follow defined transition rules.
- Datetimes shall be timezone-aware.

### NFR-04: Maintainability
- Backend functionality shall be organized into Django applications.
- Frontend functionality shall use reusable React components.
- Business rules shall be separated from presentation logic.
- API contracts and important architectural decisions shall be documented.
- Automated tests shall accompany implemented functionality.

### NFR-05: Usability and Accessibility
- Interfaces shall be understandable and responsive.
- Forms shall provide meaningful validation feedback.
- Users shall see only functionality appropriate to their permissions.
- Core workflows shall be usable on desktop and mobile screens.
- Accessibility considerations shall be incorporated into interface development.

### NFR-06: Scalability
- The architecture shall support increasing customers, requests and operational records.
- Database indexes shall be introduced where justified.
- Background processing shall be considered for tasks that should not block requests.
- Application modules shall have clearly defined responsibilities.

### NFR-07: Observability
- Application errors shall be logged.
- Important operational actions shall be traceable.
- Payment processing outcomes shall be recorded.
- Logs shall not expose passwords, tokens or other secrets.

## 4. Core Business Rules

### BR-01: Operating Model
CleanCity operates its own collection services and manages its internal collection resources. Independent provider marketplace functionality is outside the initial scope.

### BR-02: Collection Ownership
Every collection request must belong to a customer and identify a valid collection location.

### BR-03: Service Availability
A collection request may only be accepted for services and locations supported by the company, subject to scheduling capacity.

### BR-04: Assignment
A collection task must be assigned to an eligible internal collection resource before execution.

### BR-05: Collection Lifecycle
The initial collection lifecycle is:

`PENDING → APPROVED → SCHEDULED → ASSIGNED → IN_PROGRESS → COMPLETED`

Additional outcomes include:

- `REJECTED`
- `CANCELLED`
- `FAILED`

Actual transitions and permitted actors must be explicitly defined and enforced on the backend.

### BR-06: Pricing
Pricing shall be calculated using the applicable configured pricing rules. The applied pricing details must be preserved on the invoice so historical invoices do not change when prices are updated.

### BR-07: Payments
A payment shall not be considered confirmed merely because a frontend reports success. Confirmation must come from a verified backend payment process.

### BR-08: Authorization
Users shall only access data and perform operations permitted by their roles and resource ownership.

### BR-09: Auditability
Important status, assignment, pricing and payment changes shall be traceable.

## 5. Initial Acceptance Criteria

The first functional release should demonstrate that:

1. A customer can register and authenticate.
2. A customer can create a collection location with an address and coordinates.
3. A customer can submit a collection request.
4. An authorized manager can review and schedule the request.
5. A manager can assign an eligible team and vehicle.
6. A collector can view and update assigned work.
7. The system records a collection outcome.
8. An invoice can be generated using an applicable pricing rule.
9. The system can record a payment transaction.
10. Authorized management users can view basic operational reports.

## 6. Scope Management

Requirements shall be implemented incrementally. Features that require external services, operational hardware, advanced optimization or additional infrastructure may be scheduled for later releases.

Changes to these requirements must be documented before they are treated as implementation commitments.