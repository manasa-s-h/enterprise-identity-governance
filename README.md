# IdentityGuard – Enterprise Identity Governance & Zero Trust Platform

An enterprise-inspired Identity and Access Management (IAM) platform designed to demonstrate identity governance, Zero Trust security, role-based access control, employee lifecycle automation, access reviews, and cloud infrastructure automation.

IdentityGuard simulates how an enterprise manages employee identities and access throughout the employee lifecycle while enforcing security policies and maintaining an auditable record of identity-related activities.

**Project Status:** Core IAM application implemented. Enterprise cloud and infrastructure integrations are planned.

## Project Highlights

- Built an IAM application using FastAPI, React, and PostgreSQL.
- Implemented Joiner-Mover-Leaver (JML) identity lifecycle workflows.
- Developed role-based access control (RBAC) and permission-based API authorization.
- Added access requests, approval workflows, and access reviews.
- Implemented employee credential/JWT authentication and Keycloak-based OIDC authentication.
- Added audit logging and Zero Trust access evaluation using employee status, permissions, device trust, and risk level.
- Containerized the frontend and backend using Docker.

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

- Employee ID and password authentication using the backend JWT login endpoint.
- Keycloak-based authentication using OpenID Connect (OIDC).
- Backend-managed Keycloak sessions.
- JWT validation and protected API endpoints.
- Password hashing for employee credential authentication.
- Active employee validation during login.
- Keycloak session restoration and token refresh handling.
- Logout and session cleanup for both authentication flows.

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

## Application Screenshots

### Application Login
![IdentityGuard application login](screenshots/login.png)

### Keycloak Identity Provider Login
![IdentityGuard Keycloak login](screenshots/keycloak-login.png)

### Dashboard
![IdentityGuard dashboard](screenshots/dashboard.png)

### Employee Management
![Employee management](screenshots/employees.png)

### Roles and Permissions
![Roles and permissions](screenshots/roles-permissions.png)

![Role-permission mapping](screenshots/role-permission-mapping.png)

![Additional role-permission mappings](screenshots/role-permission-mapping-bottom.png)

### Access Requests
![Access requests](screenshots/access-requests.png)

### Access Reviews
![Access reviews](screenshots/access-reviews.png)

### Zero Trust Policies
![Zero Trust evaluation](screenshots/zero-trust.png)

### Audit Logs
![Audit logs](screenshots/audit-logs.png)

## Technology Stack
### Currently Implemented

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| SQLAlchemy | Database ORM |
| PostgreSQL | Primary application database |
| Pydantic | Data validation |
| Keycloak | OpenID Connect identity provider |
| JWT | Token-based authentication |
| React | Frontend application |
| Vite | Frontend development and build tooling |
| JavaScript | Frontend programming |
| CSS | Frontend styling |
| Pytest | Backend testing |
| Git | Version control |
| Docker | Backend and frontend containerization |
| Docker Compose | API and frontend orchestration |
| Nginx | Frontend production web server |
| GitHub | Source code hosting |

### Planned Enterprise Technologies

These technologies are part of the project roadmap and are not all integrated into the current application yet.

| Technology | Planned Purpose |
|---|---|
| Microsoft Entra ID | Cloud identity management |
| Microsoft Graph API | Identity provisioning and automation |
| Open Policy Agent (OPA) | Centralized authorization policies |
| Azure | Cloud infrastructure |
| Terraform | Infrastructure as Code |
| GitHub Actions | CI/CD automation |
| PowerShell | IAM administration and automation |
| Redis | Caching and background task support, if needed |

---

## Application Architecture

### Current Architecture

```text
                      USER / BROWSER
                           |
             +-------------+-------------+
             |                           |
             v                           v
       React Frontend              FastAPI Backend
       (Nginx container)           (API container)
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
          Keycloak        RBAC       Zero Trust
          OIDC Auth    Permissions   Evaluation
             |             |             |
             +-------------+-------------+
                           |
                           v
                       IAM Services
              (JML, Access Requests, Reviews)
                           |
                           v
                       SQLAlchemy
                           |
                           v
                       PostgreSQL
                           |
                           v
                       Audit Logs
```

### Future Enterprise Integrations

The following diagram illustrates planned extensions to the implemented IdentityGuard platform:

```text
              CURRENT IDENTITYGUARD PLATFORM
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
   Microsoft Entra ID  Microsoft Graph   Open Policy Agent
          |                |                |
          +----------------+----------------+
                           |
                           v
                 Extended IAM Automation

        FUTURE INFRASTRUCTURE AND OPERATIONS

              Terraform + Azure
              GitHub Actions CI/CD
              PowerShell Automation
              Centralized Monitoring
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
│   ├── core/
│   │   ├── database.py
│   │   ├── security.py
│   │   └── keycloak_security.py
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
│   │   ├── keycloak.js
│   │   └── main.jsx
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── package.json
│   └── vite.config.js
│
├── infrastructure/
│   └── keycloak/
│
├── scripts/
│   ├── bootstrap_permissions.py
│   ├── create_admin_account.py
│   ├── set_employee_password.py
│   └── migrate_sqlite_to_postgres.py
│
├── tests/
├── Dockerfile
├── .dockerignore
├── docker-compose.yml
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

Install or configure the following:

- Python 3.12 or later
- Node.js and npm
- Git
- PostgreSQL
- Docker Desktop and Docker Compose (for containerized deployment)
- Keycloak (for OpenID Connect authentication)

The application uses PostgreSQL as its primary database and Keycloak as its identity provider.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/enterprise-identity-governance.git

cd enterprise-identity-governance
```

Replace `YOUR-GITHUB-USERNAME` with the GitHub username that hosts the repository.

### 2. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure the required PostgreSQL connection, authentication settings, and Keycloak OIDC/BFF settings for your environment.

Do not commit `.env` or place passwords, client secrets, or signing keys in source control.

Ensure PostgreSQL is running, the application database and database user exist, and the configured database connection is accessible.

Ensure Keycloak is running and the `identityguard` realm and required clients are configured. The issuer URL and client settings must match your Keycloak configuration.

### 3. Set Up the Python Environment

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

### 4. Start the Backend

From the project root:

```bash
uvicorn app.main:app --reload --port 8001
```

Backend URL:

```text
http://localhost:8001
```

Swagger API documentation:

```text
http://localhost:8001/docs
```

### 5. Set Up the Frontend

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

### 6. Run Backend Tests

From the project root, activate the project virtual environment and execute:

```bash
pytest -v
```

The automated backend tests use an in-memory SQLite test database. The application itself uses PostgreSQL.

**Latest recorded test result:** 35 tests passed.

---

## Docker Deployment

IdentityGuard uses Docker to run the frontend and backend as containers.

### Container Architecture

The local containerized environment uses four containers:

| Container | Responsibility |
|---|---|
| identityguard-frontend | React production build served by Nginx |
| identityguard-api | FastAPI backend |
| identityguard-postgres | PostgreSQL application database |
| identityguard-keycloak | Keycloak OpenID Connect identity provider |

Docker Compose manages the frontend and API containers. PostgreSQL and Keycloak are started and managed separately.

All four containers communicate over the shared `identityguard_net` Docker network.

### 1. Prepare the Docker Environment

Ensure Docker Desktop is running.

Create the shared network if it does not already exist:

```bash
docker network create identityguard_net
```

If Docker reports that the network already exists, continue.

Start and configure the PostgreSQL and Keycloak containers separately, attaching both to `identityguard_net`.

### 2. Configure Backend Environment

The Compose configuration expects a private environment file at:

```text
backups/backend-docker.env
```

Create the directory and copy the example environment template:

```bash
mkdir -p backups
cp .env.example backups/backend-docker.env
```

Edit `backups/backend-docker.env` and configure the values for the Docker environment.
Use the PostgreSQL container's network alias (`postgres`) instead of `localhost` in `DATABASE_URL`.
Configure the Keycloak issuer and BFF settings to match your deployment.

The example file is a starting template. Verify that all backend-required settings are present before starting Compose.

Keep this environment file private. Do not commit it or share passwords, client secrets, or signing keys.

### 3. Build the Application Images

From the project root:

Build the FastAPI backend image:

```bash
docker build -t identityguard-api:local .
```

Build the React frontend image:

```bash
docker build -t identityguard-frontend:local ./frontend
```

### 4. Validate and Start the Application

Validate the Compose configuration:

```bash
docker compose config -q
```

Start the API and frontend:

```bash
docker compose up -d
```

Check container status:

```bash
docker compose ps
```

### 5. Access the Application

| Component | URL |
|---|---|
| React frontend | http://localhost:5173 |
| FastAPI backend | http://localhost:8001 |
| Swagger API documentation | http://localhost:8001/docs |
| Keycloak | http://identityguard.test:8080 |

For local Keycloak access, configure the host machine to resolve `identityguard.test` to `127.0.0.1`, and ensure the Keycloak client redirect and web origin settings match the frontend URL.

### 6. Stop the Application

Stop the API and frontend containers:

```bash
docker compose down
```

This command does not remove the separately managed PostgreSQL or Keycloak containers.

Do not use `docker compose down -v` when you want to preserve Docker volumes and application data.

**Deployment note:** The current setup is a local development and portfolio deployment. Keycloak uses a development configuration and should be separately configured for persistent storage and production security before production use.

---

## Security Concepts Demonstrated

IdentityGuard demonstrates practical IAM and security engineering concepts:

- Identity lifecycle management.
- Joiner-Mover-Leaver automation.
- Role-Based Access Control.
- Least privilege.
- Permission-based authorization.
- Keycloak-based OpenID Connect (OIDC) authentication.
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

- [x] Migrate SQLite application data to PostgreSQL.
- [x] Integrate Keycloak as the identity provider.
- [x] Implement OpenID Connect authentication.
- [ ] Integrate Microsoft Entra ID.
- [ ] Explore Microsoft Graph API.
- [ ] Automate identity provisioning and deprovisioning through cloud identity services.

### Phase 3 – Advanced Authorization

- [ ] Integrate Open Policy Agent.
- [ ] Externalize authorization policies.
- [ ] Add more advanced policy evaluation.
- [ ] Expand device and risk-based access controls.
- [ ] Improve access certification workflows.

### Phase 4 – Containerization

- [x] Create backend Dockerfile.
- [x] Create frontend Dockerfile.
- [x] Create Docker Compose configuration for the API and frontend.
- [x] Run the application with separate API, frontend, PostgreSQL, and Keycloak containers.
- [ ] Manage PostgreSQL and Keycloak through the same Docker Compose configuration.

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