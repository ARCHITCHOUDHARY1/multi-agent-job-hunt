# Testing in Docker

This guide explains how to run automated integration tests inside the Docker containers.

## Prerequisites

Ensure the Docker containers are running:
```bash
docker-compose up -d
```

## Running Tests from Frontend Container

The `frontend` container has access to the backend API and can be used to run API-level integration tests.

### 1. Complete Workflow Test
Tests the entire flow: Health -> Resume Upload -> Profile Query -> Job Matching -> Learning Roadmap -> WebSocket.

```bash
docker exec jobhunt_frontend python tests/test_complete_workflow.py
```

### 2. Full Functionality Test
A comprehensive test suite covering backend, frontend accessibility, agents, and database.

```bash
docker exec jobhunt_frontend python tests/test_full_functionality.py
```

## Running Tests from Backend Container

The `backend` container has access to the source code and database directly. You can run lower-level integration tests here.

### 1. Integration Test (Direct Code Execution)
Tests the agents and database interactions directly (bypassing API).

```bash
# Ensure a resume.pdf is available (you might need to copy it in)
docker cp resume.pdf jobhunt_backend:/app/resume.pdf
docker exec jobhunt_backend python tests/test_integration.py resume.pdf
```

## Configuration

The tests use environment variables to locate services:
- `API_URL`: Defaults to `http://backend:8000` (set in docker-compose.yml)
- `FRONTEND_URL`: Defaults to `http://localhost:7860` (internal to frontend container)

## Troubleshooting

- **Timeouts**: If tests fail with timeouts, it might be because the backend is downloading models (first run). Wait a few minutes and try again.
- **Connection Refused**: Ensure all containers are running (`docker-compose ps`).
