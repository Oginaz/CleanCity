# CleanCity

**Smart Waste Collection & Management System**

CleanCity is a software engineering project focused on improving waste collection and management through digital service coordination, operational management, and data-driven decision-making.

The platform is designed to provide a unified environment where waste generators, collection service providers, and administrators can interact, coordinate services, and manage waste collection activities.

## Vision

To support more efficient, transparent, and coordinated waste management through accessible digital technology.

## Problem Domain

Waste collection involves multiple stakeholders, geographically distributed operations, and time-sensitive service activities. Inefficient coordination, fragmented information, and limited operational visibility can affect service delivery.

CleanCity explores how a centralized digital platform can improve these processes through structured service requests, coordinated collection operations, and accessible management information.

## System Architecture

CleanCity follows a decoupled, API-first architecture.

- **Frontend:** React-based web application.
- **Backend:** Django and Django REST Framework.
- **Database:** PostgreSQL.
- **Communication:** RESTful APIs using JSON.

The architecture separates presentation, application logic, and data management to support maintainability, extensibility, and independent development.

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React, JavaScript, Vite |
| Backend | Python, Django, Django REST Framework |
| Database | PostgreSQL |
| API | REST, JSON |
| Version Control | Git, GitHub |
| Code Quality | ESLint |

External services and integrations will be introduced where required by the system's evolving requirements.

## Repository Structure

```text
CleanCity/
├── backend/       # Django backend
├── frontend/      # React frontend
├── docs/          # Project documentation
├── .gitignore
├── AGENTS.md      # Coding agent instructions
├── CLAUDE.md      # Claude Code project guidance
└── README.md
```

## Getting Started

### Prerequisites

- Python 3
- Node.js and npm
- PostgreSQL
- Git

### Clone the repository

```bash
git clone https://github.com/Oginaz/CleanCity.git
cd CleanCity
```

### Backend

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configure the required environment variables and database before starting the application.

```bash
python manage.py runserver
```

### Frontend

In a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Consult the project documentation for additional configuration and development instructions.

## Documentation

Detailed technical documentation is maintained separately in the `docs/` directory.

This includes system requirements, architecture decisions, database design, API specifications, development practices, and implementation records.

## Development Principles

CleanCity is developed with an emphasis on:

- Modular and maintainable architecture.
- Separation of concerns.
- API-first development.
- Secure authentication and authorization.
- Data integrity and validation.
- Automated testing and quality assurance.
- Documented technical decisions.
- Incremental implementation and review.

## Project Status

CleanCity is under active development. The repository currently contains the initial frontend and backend project structure. Functional capabilities will be documented as they are implemented and verified.

## License

The project's licensing terms will be established separately.

---

**CleanCity**  
*Building smarter, more coordinated waste management solutions.*