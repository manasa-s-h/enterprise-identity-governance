# IdentityGuard – Enterprise Identity Governance & Zero Trust Platform

An enterprise-inspired Identity and Access Management (IAM) platform designed to demonstrate identity governance, Zero Trust security, role-based access control, employee lifecycle automation, access reviews, and cloud infrastructure automation.

IdentityGuard simulates how an enterprise manages employee identities and access throughout the employee lifecycle while enforcing security policies and maintaining an auditable record of identity-related activities.

**Project Status:** Core IAM application implemented. Enterprise cloud and infrastructure integrations are planned.

---

## Project Overview

IdentityGuard is designed around a common enterprise identity governance challenge:

How can an organization ensure that employees receive the correct access when they join, change roles, or leave the company?

The platform implements a Joiner-Mover-Leaver (JML) lifecycle:

- **Joiner:** Create an employee account and automatically assign baseline access.
- **Mover:** Update employee department or job title and initiate access reviews for existing roles.
- **Leaver:** Deactivate an employee, revoke assigned roles, and record the action in the audit log.

The project also includes access requests, approval workflows, manager relationships, Zero Trust policy evaluation, and audit logging.

## Implemented Features

### 1. Employee Lifecycle Management (JML)

- Create employee accounts.
- Assign managers to employees.
- Automatically assign baseline Employee roles.
- Update employee information.
- Support employee department and job-title changes.
- Initiate access reviews when employees change positions.
- Deactivate employees.
- Revoke employee roles during deactivation.
- Prevent manager deactivation while active direct reports remain.
- Maintain employee-manager relationships.

### 2. Role-Based Access Control (RBAC)

- Create and manage roles.
- Create and manage permissions.
- Assign roles to employees.
- Remove roles from employees.
- Associate permissions with roles.
- Enforce permission-based API authorization.
- Restrict unauthorized access to protected endpoints.

### 3. Authentication and Security

- Employee ID and password authentication.
- JWT-based authentication.
- Password hashing.
- Active employee validation during login.
- Protected API endpoints.
- Session-based frontend authentication.
- Logout and session cleanup.

### 4. Access Request Management

- Submit employee access requests.
- Track pending access requests.
- Approve or reject requests.
- Enforce access approval permissions.
- Prevent employees from approving their own requests.
- Assign requested roles only after approval.
- Record approval decisions.

### 5. Access Reviews and Certifications

- Create access reviews.
- Assign reviews to employee managers or reviewers.
- Review existing employee role assignments.
- Approve or revoke access.
- Prevent self-review.
- Prevent unauthorized reviewers from processing reviews.
- Prevent duplicate processing of completed reviews.
- Record review decisions in audit logs.

### 6. Zero Trust Policy Engine

Implements a basic Zero Trust evaluation workflow.

The policy engine evaluates:

- Employee account status.
- Required permissions.
- Device trust status.
- Risk level.

Example policy scenarios:

| Condition | Expected decision |
|---|---|
| Active employee, required permission, trusted device, LOW risk | ALLOW |
| Active employee, untrusted device | DENY |
| Active employee, HIGH risk | DENY |
| Inactive employee | DENY |
| Employee without required permission | DENY |

Each evaluation is recorded in the audit log.

### 7. Audit Logging

- Record employee lifecycle events.
- Record role and permission-related activities.
- Record access request decisions.
- Record access review decisions.
- Record Zero Trust evaluations.
- Record employee deactivation events.
- Track the acting employee, action, resource, status, and timestamp.
- Retrieve audit records through protected APIs.

### 8. Organizational Hierarchy

- Assign managers to employees.
- Retrieve direct reports.
- Reassign employee managers.
- Prevent self-management.
- Prevent circular management relationships.
- Prevent deactivation of managers with active direct reports.

### 9. Frontend Dashboard

Built with React and provides:

- Overview dashboard.
- Employee management.
- Organizational hierarchy.
- Roles and permissions.
- Access requests.
- Access reviews.
- Audit logs.
- Zero Trust evaluation interface.
- Employee deactivation controls.
- Login and logout functionality.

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
| JWT | Authentication |
| React | Frontend application |
| Vite | Frontend development and build tooling |
| JavaScript | Frontend programming |
| CSS | Frontend styling |
| Pytest | Backend testing |
| Git | Version control |
| GitHub | Source code hosting |

### Planned Enterprise Technologies

These technologies are part of the project roadmap and are not all integrated into the current application yet.

| Technology | Planned Purpose |
|---|---|
| PostgreSQL | Enterprise relational database |
| Keycloak | Identity provider and authentication |
| Microsoft Entra ID | Cloud identity management |
| Microsoft Graph API | Identity provisioning and automation |
| Open Policy Agent (OPA) | Centralized authorization policies |
| Azure | Cloud infrastructure |
| Terraform | Infrastructure as Code |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| GitHub Actions | CI/CD automation |
| PowerShell | IAM administration and automation |
| Redis | Caching and background task support, if needed |

---

## Application Architecture

### Current Architecture

```text
                 USER
                  |
                  v
          React Frontend
             (Vite)
                  |
                  v
           FastAPI Backend
                  |
       +----------+----------+
       |          |          |
       v          v          v
 Authentication  RBAC    Zero Trust
       |          |          |
       +----------+----------+
                  |
                  v
            SQLAlchemy
                  |
                  v
              SQLite
                  |
                  v
              Audit Logs
```

### Planned Enterprise Architecture

```text
                  USERS
                    |
                    v
             React Frontend
                    |
                    v
              FastAPI Backend
                    |
          +---------+---------+
          |         |         |
          v         v         v
       Keycloak    RBAC      OPA
          |         |         |
          +---------+---------+
                    |
                    v
             Identity Services
                    |
          +---------+----------+
          |                    |
          v                    v
   Microsoft Entra ID     Microsoft Graph
          |                    |
          +---------+----------+
                    |
                    v
             PostgreSQL
                    |
                    v
              Audit Logging

        INFRASTRUCTURE AND AUTOMATION

          Terraform + Azure
          Docker + Docker Compose
          GitHub Actions
          PowerShell Automation
```

---

## Project Structure

```text
enterprise-identity-governance/
│
├── app/
│   ├── api/
│   │   ├── employees.py
│   │   ├── roles.py
│   │   ├── permissions.py
│   │   ├── role_permissions.py
│   │   ├── access_requests.py
│   │   ├── access_reviews.py
│   │   ├── audit_logs.py
│   │   ├── zero_trust.py
│   │   └── auth.py
│   │
│   ├── core/
│   │   ├── database.py
│   │   └── security.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── policies/
│   ├── services/
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── scripts/
│   ├── bootstrap_permissions.py
│   ├── create_admin_account.py
│   └── set_employee_password.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following:

- Python 3
- Node.js and npm
- Git

The current application runs locally and uses SQLite for development.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/enterprise-identity-governance.git

cd enterprise-identity-governance
```

Replace `YOUR-GITHUB-USERNAME` with your GitHub username.

### 2. Set Up the Python Environment

```bash
python3 -m venv .venv
```

Activate the environment on macOS:

```bash
source .venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Start the Backend

From the project root:

```bash
uvicorn app.main:app --reload --port 8001
```

Backend URL:

```text
http://127.0.0.1:8001
```

Swagger API documentation:

```text
http://127.0.0.1:8001/docs
```

### 4. Set Up the Frontend

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 5. Run Backend Tests

From the project root, activate the project virtual environment and execute:

```bash
pytest -v
```

**Latest recorded test result:** 35 tests passed.

---

## Security Concepts Demonstrated

IdentityGuard demonstrates practical IAM and security engineering concepts:

- Identity lifecycle management.
- Joiner-Mover-Leaver automation.
- Role-Based Access Control.
- Least privilege.
- Permission-based authorization.
- JWT authentication.
- Password hashing.
- Manager-based access reviews.
- Separation of duties.
- Access approval workflows.
- Zero Trust policy evaluation.
- Device trust evaluation.
- Risk-based access decisions.
- Employee deactivation and role revocation.
- Security audit logging.
- Organizational hierarchy management.

---

## Enterprise Development Roadmap

The project will be expanded incrementally.

### Phase 1 – Core IAM Platform

- [x] FastAPI backend.
- [x] React frontend.
- [x] Employee lifecycle management.
- [x] Role-Based Access Control.
- [x] JWT authentication.
- [x] Access requests and approvals.
- [x] Access reviews.
- [x] Zero Trust policy evaluation.
- [x] Audit logging.
- [x] Organizational hierarchy.
- [x] Automated backend tests.

### Phase 2 – Database and Identity Provider Integration

- [ ] Migrate SQLite to PostgreSQL.
- [ ] Integrate Keycloak.
- [ ] Implement OpenID Connect authentication.
- [ ] Integrate Microsoft Entra ID.
- [ ] Explore Microsoft Graph API.
- [ ] Automate identity provisioning and deprovisioning.

### Phase 3 – Advanced Authorization

- [ ] Integrate Open Policy Agent.
- [ ] Externalize authorization policies.
- [ ] Add more advanced policy evaluation.
- [ ] Expand device and risk-based access controls.
- [ ] Improve access certification workflows.

### Phase 4 – Containerization

- [ ] Create backend Dockerfile.
- [ ] Create frontend Dockerfile.
- [ ] Create Docker Compose configuration.
- [ ] Containerize PostgreSQL and Keycloak.
- [ ] Run the application as a multi-container environment.

### Phase 5 – Cloud Infrastructure with Azure

- [ ] Learn Azure resource management.
- [ ] Deploy selected application resources to Azure.
- [ ] Explore Azure networking and security.
- [ ] Configure managed identities where appropriate.
- [ ] Integrate cloud identity services.
- [ ] Apply cloud security best practices.

### Phase 6 – Infrastructure as Code with Terraform

- [ ] Learn Terraform fundamentals.
- [ ] Create reusable Terraform configuration.
- [ ] Define Azure infrastructure as code.
- [ ] Use variables and outputs.
- [ ] Manage Terraform state securely.
- [ ] Implement infrastructure deployment workflows.

### Phase 7 – IAM Automation with PowerShell

- [ ] Automate user administration.
- [ ] Automate identity lifecycle operations.
- [ ] Integrate with Microsoft Entra ID.
- [ ] Explore Microsoft Graph PowerShell.
- [ ] Automate access reporting.

### Phase 8 – CI/CD and DevSecOps

- [ ] Configure GitHub Actions.
- [ ] Automate backend testing.
- [ ] Automate frontend builds.
- [ ] Add code quality checks.
- [ ] Add dependency and security scanning.
- [ ] Automate container image builds.
- [ ] Explore deployment pipelines.

### Phase 9 – Enterprise Monitoring and Reporting

- [ ] Improve audit dashboards.
- [ ] Add identity governance metrics.
- [ ] Expand security event reporting.
- [ ] Explore centralized logging.
- [ ] Add monitoring and alerting.

---

## Project Goals

The goal of IdentityGuard is to build a practical portfolio project demonstrating skills relevant to:

- Identity and Access Management (IAM) Engineer.
- Identity Governance Engineer.
- Cloud Engineer.
- Cloud Security Engineer.
- Security Automation Engineer.
- DevSecOps Engineer.

The project is intended to demonstrate not only application development, but also enterprise identity governance, security architecture, automation, cloud infrastructure, and operational practices.

---

## Cost and Development Approach

The project is designed to prioritize local development and free or open-source tools wherever practical.

Examples include:

- Terraform CLI.
- Keycloak.
- Open Policy Agent.
- PowerShell.
- Docker Desktop's eligible free usage.
- GitHub Actions within its free usage allowance.

Azure and certain Microsoft identity features may require paid subscriptions or licenses. Cloud resources will be deployed selectively, with costs checked before deployment.

---

## Disclaimer

IdentityGuard is an educational and portfolio project inspired by enterprise IAM architecture. It is not intended to be deployed as a production identity governance system without additional security reviews, testing, hardening, monitoring, and operational controls.

---

## Author

**IdentityGuard – Enterprise Identity Governance & Zero Trust Platform**

Built as a hands-on IAM, cloud security, and automation engineering portfolio project.