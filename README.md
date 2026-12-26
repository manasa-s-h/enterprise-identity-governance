# IdentityGuard – Enterprise Identity Governance & Zero Trust Platform

An enterprise-inspired Identity Governance and Administration (IGA) platform designed to demonstrate employee identity lifecycle management, role-based access control, access governance, Zero Trust security, and cloud infrastructure automation.

IdentityGuard simulates how organizations manage employee identities, control application access, automate Joiner-Mover-Leaver (JML) processes, and enforce security policies throughout the employee lifecycle.

The long-term goal is to evolve this application into a cloud-ready enterprise IAM platform integrating Microsoft Entra ID, Keycloak, Open Policy Agent, Azure, Terraform, Docker, and CI/CD automation.

---

## Project Overview

Imagine an organization with thousands of employees across departments such as:

- Human Resources
- Information Technology
- Engineering
- Finance
- Security
- Operations

Every employee requires appropriate access to company applications and resources.

When an employee joins, changes departments, or leaves, their access must be managed securely and consistently.

IdentityGuard demonstrates how these processes can be automated.

### Example: New Employee Onboarding

1. HR creates an employee account.
2. The system records the employee's department, job title, and manager.
3. The employee receives a baseline role.
4. Additional access can be requested.
5. Authorized reviewers approve or reject access.
6. Approved roles are assigned.
7. All identity and access activities are recorded in audit logs.

When an employee leaves the organization, the system deactivates the account and revokes assigned roles.

---

## Implemented Features

### 1. Employee Identity Lifecycle Management

- Employee onboarding and account creation.
- Joiner-Mover-Leaver (JML) lifecycle automation.
- Automatic baseline Employee role assignment.
- Department and job-title changes.
- Manager assignment and reassignment.
- Organizational hierarchy and direct-report management.
- Employee deactivation.
- Automatic role revocation during deactivation.
- Prevention of manager deactivation when active direct reports remain assigned.
- Audit logging of employee lifecycle events.

### 2. Role-Based Access Control (RBAC)

- Role creation and management.
- Permission creation and management.
- Role-to-permission mapping.
- Employee role assignment and removal.
- Permission-based API authorization.
- Least-privilege access enforcement.
- Permission management restricted to authorized administrators.

### 3. Access Request and Approval Workflow

- Employee access requests.
- Pending access request tracking.
- Authorized approval and rejection.
- Automatic role assignment after approval.
- Prevention of self-approval.
- Audit logging of access decisions.

### 4. Zero Trust Policy Engine

- Employee identity and account-status validation.
- Permission verification.
- Trusted-device evaluation.
- Risk-level evaluation.
- Context-aware access decisions.
- Allow or deny decisions.
- Zero Trust decision audit logging.

Supported risk levels:

- LOW
- MEDIUM
- HIGH

### 5. Access Reviews and Certifications

- Access review creation.
- Reviewer assignment.
- Manager-based review workflows.
- Employee role certification.
- Role revocation through access reviews.
- Prevention of self-review.
- Prevention of duplicate or completed review decisions.
- Audit logging of review outcomes.

### 6. Audit Logging and Compliance

- Employee lifecycle audit events.
- Role and permission change tracking.
- Access request approval records.
- Access review decision records.
- Zero Trust allow and deny events.
- Actor and resource tracking.
- Historical audit event retrieval.

### 7. Authentication and Application Security

- JWT-based authentication.
- Secure password hashing.
- Authenticated API endpoints.
- Permission-based access control.
- Inactive employee login prevention.
- Role-based authorization.

---

## Technology Stack

### Currently Implemented

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| SQLAlchemy | Database ORM |
| SQLite | Development database |
| Pydantic | Data validation |
| React | Frontend development |
| Vite | Frontend development server |
| JavaScript | Frontend functionality |
| CSS | User interface styling |
| Pytest | Backend testing |
| Git | Version control |

### Planned Enterprise Technologies

| Technology | Planned Purpose |
|---|---|
| Postgre