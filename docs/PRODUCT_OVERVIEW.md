# CleanCity — Product Overview

## 1. Product Identity

**Product Name:** CleanCity  
**Product Category:** Smart Waste Collection and Management Platform  
**Architecture:** API-first, decoupled client-server architecture  
**Primary Users:** Residents, businesses, operations managers, waste collectors and system administrators.

## 2. Product Vision

To improve waste collection and management through an integrated digital platform that enables efficient service coordination, operational visibility, accountable service delivery and data-driven decision-making.

## 3. Product Description

CleanCity is a company-operated waste collection and management platform that digitizes the processes involved in requesting, scheduling, executing, tracking and managing waste collection services.

The platform connects customers with CleanCity's internal operations through a centralized system.

Customers can register, manage collection locations, request waste collection, select available services, track collection progress, receive invoices, make payments and provide feedback.

Operations managers coordinate collection activities by reviewing requests, scheduling services, allocating collection teams and vehicles, and monitoring service execution.

Waste collectors access assigned jobs, view collection locations, update task statuses and record collection outcomes.

Administrators oversee the platform, manage users and service configurations, and access operational and financial information.

## 4. Operating Model

CleanCity operates its own waste collection services.

The company manages:
- Collection personnel and teams.
- Collection vehicles and equipment.
- Customer service requests.
- Collection schedules and assignments.
- Service pricing and subscriptions.
- Customer billing and payment records.
- Operational performance and reporting.

Independent waste collection providers and third-party service marketplaces are outside the initial product scope.

## 5. Target Users

### 5.1 Residents
Individuals and households requesting waste collection services.

### 5.2 Businesses and Organizations
Commercial establishments and institutions requiring regular, bulk or specialized waste collection services.

### 5.3 Operations Managers
Personnel responsible for coordinating daily collection activities, resources, schedules and service delivery.

### 5.4 Waste Collectors
Personnel responsible for executing assigned collection activities and recording service outcomes.

### 5.5 System Administrators
Authorized personnel responsible for platform administration, access control, configurations and oversight.

## 6. Core Product Capabilities

### 6.1 Identity and Access Management
User registration, authentication, profile management, role assignment and authorization.

### 6.2 Customer and Location Management
Customer profiles, multiple collection addresses, manually entered addresses, GPS coordinates and service-area management.

### 6.3 Waste and Service Management
Waste categories, collection service definitions, service availability and configurable service requirements.

### 6.4 Collection Request Management
One-time and recurring requests, request validation, approval, scheduling, cancellation and collection status tracking.

### 6.5 Operational Management
Internal collection teams, staff, vehicles, task assignments, routes, collection schedules and operational exceptions.

### 6.6 Pricing and Billing
Fixed service pricing, quantity-based pricing, subscriptions, invoices, payment records and financial reconciliation.

### 6.7 Customer Communication
Collection confirmations, scheduling updates, status notifications, payment notifications and service announcements.

### 6.8 Complaints and Feedback
Customer feedback, service complaints, issue resolution and service quality monitoring.

### 6.9 Analytics and Reporting
Collection performance, service demand, operational efficiency, financial performance and waste management statistics.

### 6.10 Recycling and Waste Recovery
Recording recyclable materials and recovered waste quantities to support environmental reporting and future sustainability initiatives.

## 7. Collection Workflow

The intended operational workflow is:

1. A customer creates an account and registers a collection location.
2. The customer selects an available service and submits a collection request.
3. The system validates the request, location, service availability and applicable pricing.
4. An operations manager reviews and schedules the request.
5. An available collection team and vehicle are assigned.
6. The collector receives the assignment and performs the collection.
7. The collector records the outcome and supporting evidence where required.
8. The system updates the collection record and informs the customer.
9. The applicable invoice and payment records are maintained.
10. Management can monitor the completed service through operational reports.

## 8. Pricing Model

CleanCity will support three pricing mechanisms:

- **Fixed pricing:** A predefined charge for a particular collection service or waste category.
- **Quantity-based pricing:** Charges determined by measurable waste quantities, such as weight, volume or number of containers.
- **Subscription pricing:** Recurring service plans with defined collection frequency and billing arrangements.

The pricing engine should support configurable pricing rules, effective dates and historical price records. Each invoice must preserve the price and calculation applied when it was generated.

## 9. Location Model

A collection location should support:

- Physical address and descriptive location information.
- Latitude and longitude.
- Optional map-based location selection.
- Customer-provided location instructions.
- Service-area association.
- Validation of service availability.

Addresses and coordinates should be treated as complementary location information rather than mutually exclusive alternatives.

## 10. Product Scope

### Initial Product Scope
- Customer and staff accounts.
- Role-based authorization.
- Customer and location management.
- Waste categories and collection services.
- Collection requests and scheduling.
- Internal teams, vehicles and assignments.
- Collection status tracking.
- Basic pricing and invoicing.
- Payment records.
- Notifications and complaints.
- Basic operational reporting.

### Future Enhancements
- Advanced route optimization.
- Automated dispatching.
- GPS-based live vehicle tracking.
- Advanced subscription management.
- Predictive collection demand.
- Waste generation and recovery analytics.
- Advanced operational intelligence.

## 11. Technical Direction

CleanCity will use:

- React and Vite for the frontend.
- Python and Django for backend application logic.
- Django REST Framework for REST APIs.
- PostgreSQL for persistent data storage.
- JWT-based authentication, subject to the final token security design.
- OpenStreetMap and Leaflet for geographic visualization.
- M-Pesa Daraja for planned payment integration.

The frontend and backend will be independently structured and communicate through versioned REST APIs.

## 12. Product Principles

1. Operational accuracy and accountability.
2. Secure, role-based access to information.
3. Reliable collection lifecycle management.
4. Maintainable and modular application architecture.
5. Accurate financial records.
6. Traceable operational changes.
7. Customer visibility and service transparency.
8. Extensibility without unnecessary complexity.

## 13. Product Definition Status

This document establishes the intended product direction and scope. It is not a statement that the described functionality has already been implemented.

Changes to product scope and operating assumptions should be documented and reviewed before implementation.