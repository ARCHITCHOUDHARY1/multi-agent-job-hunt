# 🐳 Docker Hub Deployment Guide

This guide will help you build and push your Multi-Agent Job Hunt System to Docker Hub.

---

## ✅ Prerequisites

1. **Docker Desktop Installed**: Ensure Docker is running.
2. **Docker Hub Account**: Create one at [hub.docker.com](https://hub.docker.com/).
3. **Logged In**: Run `docker login` in your terminal.

---

## 🚀 Quick Deployment (Windows)

We have provided an automated script to handle the build and push process.

1. Run the deployment script:
   ```cmd
   deploy_to_dockerhub.bat
   ```
2. Enter your Docker Hub username when prompted.
3. Wait for the build and push to complete.

---

## 🛠️ Manual Deployment Steps

If you prefer to do it manually, follow these steps:

### 1. Build Images

Replace `yourusername` with your actual Docker Hub username.

```bash
# Build Backend
docker build -t yourusername/jobhunt-backend:latest -f Dockerfile.backend .

# Build Frontend
docker build -t yourusername/jobhunt-frontend:latest -f Dockerfile.frontend .
```

### 2. Push Images

```bash
# Push Backend
docker push yourusername/jobhunt-backend:latest

# Push Frontend
docker push yourusername/jobhunt-frontend:latest
```

### 3. Verify on Docker Hub

Go to your [Docker Hub Profile](https://hub.docker.com/) and check that both repositories (`jobhunt-backend` and `jobhunt-frontend`) are present.

---

## 🌍 Running from Docker Hub

Once pushed, anyone can run your application using this `docker-compose.yml` configuration:

```yaml
version: '3.8'
services:
  backend:
    image: yourusername/jobhunt-backend:latest
    ports:
      - "8000:8000"
    environment:
      - GROQ_API_KEY=your_key
      - SERPAPI_API_KEY=your_key
      # ... other env vars

  frontend:
    image: yourusername/jobhunt-frontend:latest
    ports:
      - "7860:7860"
    environment:
      - API_URL=http://backend:8000
```

---

## 🐛 Troubleshooting

- **Access Denied**: Run `docker login` again.
- **Build Failed**: Check if Docker Desktop is running.
- **Slow Upload**: Docker images can be large; ensure you have a stable internet connection.
