# Smart Task Management System

Python Flask web app with PostgreSQL, REST APIs, WebSockets, and analytics.

## Tech Stack

- Python + Flask (backend)
- PostgreSQL (database)
- Pandas & NumPy (analytics)
- Flask-SocketIO (WebSockets)
- Docker Compose (deployment)

## Features

- User registration, login, logout
- CRUD task management (REST API + HTML UI)
- Priority levels (Low / Medium / High)
- Status tracking (Pending / In Progress / Done)
- Analytics dashboard (total, completed, pending, completion %)
- Real-time task updates via WebSockets
- Responsive frontend

## Quick Start (Docker)

```bash
docker-compose up --build
```

Visit http://localhost:5000

## Manual Setup

1. Create a virtualenv and install dependencies:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Set environment variables:
```bash
set DATABASE_URL=postgresql://taskuser:taskpass@localhost:5432/taskdb
set SECRET_KEY=your-secret-key
```

3. Run:
```bash
python run.py
```

## REST API Endpoints

| Method | Endpoint          | Auth Required | Description     |
|--------|-------------------|---------------|-----------------|
| GET    | /api/tasks        | Yes           | List user tasks |
| POST   | /api/tasks        | Yes           | Create task     |
| PUT    | /api/tasks/<id>   | Yes           | Update task     |
| DELETE | /api/tasks/<id>   | Yes           | Delete task     |
