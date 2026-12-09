# Backend architecture

CleanCity is a versioned Django REST Framework API. Domain ownership follows the nine Django applications: accounts, locations, waste, collection management, operations, billing, communications, feedback, and analytics. Serializers validate input, viewsets provide pagination/filtering hooks, and model/service methods enforce lifecycle and integrity rules.

Authentication is JWT-based. Backend permissions remain authoritative: customers are filtered to their own records, staff operations use explicit role permissions, and lifecycle changes use centralized transition rules. External M-Pesa verification is intentionally not simulated; payment records remain pending until a verified provider workflow is added.
