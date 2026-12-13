# Event Ticket Booking System

A full-stack event ticket booking application that allows users to discover events, book tickets, manage bookings, join waitlists, and access digital tickets with QR codes. Administrators can manage events, monitor seat availability, and validate tickets.

## 1. Project Overview

The Event Ticket Booking System is designed to simplify event management and ticket booking through a web-based application.

The application provides separate functionality for customers and administrators, with authentication and role-based access control.

### Key Objectives

- Provide a user-friendly event discovery and booking experience.
- Prevent overbooking through controlled seat allocation.
- Allow customers to manage bookings and cancellations.
- Support waitlists when events are fully booked.
- Generate digital tickets with QR codes.
- Provide administrators with event management and ticket validation functionality.

## 2. Features

### Customer Features

- User registration and login.
- JWT-based authentication.
- Browse upcoming events.
- Search and filter events.
- View event details.
- Book multiple tickets.
- View booking history.
- Cancel eligible bookings.
- Join and manage waitlists.
- View digital tickets.
- Download ticket QR codes.

### Administrator Features

- Secure administrator login.
- Create events.
- Update event details.
- Delete events.
- Add seats to existing events.
- View event information and seat availability.
- Scan and validate ticket QR codes.

### Security Features

- Password hashing.
- JWT authentication.
- Role-based authorization.
- Protected API endpoints.
- Booking ownership verification.
- Ticket validation.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React.js |
| Build Tool | Vite |
| Styling | CSS |
| Routing | React Router |
| API Integration | Axios |
| QR Scanning | html5-qrcode |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Database | SQLite |
| Authentication | JWT |
| Password Security | Argon2 |
| API Documentation | Swagger UI |
| Testing | Pytest |
| Database Migrations | Alembic |

## 4. System Architecture

The application follows a frontend-backend architecture.

### Frontend

The React application handles user interactions, authentication state, event browsing, booking workflows, waitlist management, digital tickets, and administrator operations.

### Backend

The FastAPI application exposes REST APIs and handles business logic, authentication, authorization, booking operations, ticket generation, and event management.

### Database

SQLAlchemy manages communication between the backend and the SQLite database.

### Architecture Flow

User → React Frontend → Axios API Client → FastAPI Backend → Services and Repositories → SQLAlchemy → SQLite Database

## 5. Backend Architecture

The backend follows a modular structure.

- `api/` – API route definitions.
- `core/` – Configuration, database, and security utilities.
- `models/` – Database models.
- `repositories/` – Database access operations.
- `schemas/` – Request and response validation.
- `services/` – Application business logic.
- `tests/` – Unit, integration, and API tests.

## 6. Database Design

The application uses relational database models to manage users, events, bookings, waitlists, and tickets.

### Main Entities

**User**
- User ID
- Name
- Email
- Hashed password
- Role

**Event**
- Event ID
- Event code
- Name
- Venue
- Category
- Description
- Date and time
- Ticket price
- Total seats
- Available seats

**Booking**
- Booking ID
- User ID
- Event ID
- Number of tickets
- Total price
- Booking status
- Booking timestamp

**Waitlist**
- Waitlist ID
- User ID
- Event ID
- Requested ticket quantity
- Queue position
- Status
- Creation timestamp

**Ticket**
- Ticket ID
- Booking ID
- Event ID
- Ticket code
- QR token or associated QR data
- Ticket status
- Check-in timestamp

Relationships:
- One user can create multiple bookings.
- One event can have multiple bookings.
- One booking can generate multiple tickets.
- Users can have multiple waitlist entries.
- Tickets are associated with their corresponding bookings and events.

## 7. API Documentation

The backend provides REST APIs for authentication, event management, bookings, cancellations, waitlists, and tickets.

Swagger documentation is available at:

`http://127.0.0.1:8000/docs`

### Authentication APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register user |
| POST | `/api/auth/login` | Authenticate user |
| GET | `/api/auth/me` | Get current user |

### Event APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/events` | List events |
| GET | `/api/events/search` | Search and filter events |
| POST | `/api/events` | Create event |
| PUT | `/api/events/{event_id}` | Update event |
| DELETE | `/api/events/{event_id}` | Delete event |
| POST | `/api/events/{event_id}/add-seats` | Add seats |

### Booking APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/events/{event_id}/book` | Book tickets |
| GET | `/api/bookings/me` | View booking history |
| POST | `/api/bookings/{booking_id}/cancel` | Cancel booking |

### Waitlist APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/events/{event_id}/waitlist` | Join waitlist |
| GET | `/api/waitlist/me` | View waitlist |
| DELETE | `/api/waitlist/{waitlist_id}` | Cancel waitlist entry |

### Ticket APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tickets/me` | View digital tickets |
| GET | `/api/tickets/{ticket_id}/qr` | Generate/download QR image |
| POST | `/api/tickets/validate` | Validate ticket QR token |

## 8. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Node.js and npm.
- Git.

### Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Event-Ticket-Booking-System
```

### Backend Setup

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Create the backend `.env` file using `.env.example` and configure the required environment variables.

Create or migrate the database using the project's configured database setup.

Create an administrator account:

```powershell
python create_admin.py
```

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

Swagger URL:

`http://127.0.0.1:8000/docs`

### Frontend Setup

Open another terminal:

```powershell
cd frontend

npm install
```

Create the frontend `.env` file using `.env.example`.

Start the frontend:

```powershell
npm run dev
```

Frontend URL:

`http://localhost:5173`

### Production Build

```powershell
npm run build
```

## 9. Testing

Backend testing is performed using Pytest.

Run all tests:

```powershell
cd backend

pytest -v
```

Run tests with coverage:

```powershell
pytest --cov=app --cov-report=term-missing
```

Generate an HTML coverage report:

```powershell
pytest --cov=app --cov-report=html
```

The HTML report is generated inside `backend/htmlcov/`.

The test suite covers authentication, event operations, booking workflows, cancellation, waitlists, ticket generation, and API behavior, according to the implemented tests.

## 10. Screenshots

Application screenshots are maintained in the `screenshots/` directory.


## 11. AI Tool Usage

AI tools were used as development assistants during the project.

Their usage included:

- Understanding and breaking down project requirements.
- Exploring application architecture and implementation approaches.
- Brainstorming test cases.
- Debugging errors.
- Reviewing implementation decisions.
- Improving documentation.

All generated code and suggestions were reviewed and tested against the actual application. AI-generated output was not treated as proof of correctness.

The developer remains responsible for implementation, verification, and final project decisions.

Refer to `prompts/` for the AI interaction records included with the submission.

## 12. Engineering Decisions

- FastAPI was selected to build a structured and efficient REST API.
- SQLAlchemy was used for database interaction and model management.
- JWT authentication supports protected endpoints.
- Role-based authorization separates customer and administrator functionality.
- A modular backend structure separates routing, business logic, validation, and database operations.
- React provides a component-based frontend.
- QR codes support digital ticket identification and validation.
- Automated tests help verify core application workflows.

## 13. Future Improvements

- Payment gateway integration.
- Email booking confirmations.
- PostgreSQL deployment for production.
- Advanced analytics and revenue reporting.
- Automated waitlist promotion.
- Ticket PDF generation.
- Cloud deployment.
- Enhanced monitoring and logging.


