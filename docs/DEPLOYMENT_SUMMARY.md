# 🐳 Docker Hub Deployment Summary

> **Status**: Deployed to Docker Hub  
> **User**: architchy  
> **Date**: November 22, 2024

---

## 📦 Docker Images

Your application is now hosted on Docker Hub and can be pulled from anywhere.

| Service | Docker Hub Repository | Tag |
|---------|----------------------|-----|
| **Backend** | `architchy/jobhunt-backend` | `latest` |
| **Frontend** | `architchy/jobhunt-frontend` | `latest` |

---

## 🚀 How to Run (Anywhere)

You don't need the source code to run the application anymore. You only need Docker and the `docker-compose.hub.yml` file.

### 1. Download Compose File
Save the provided `docker-compose.hub.yml` file to your server or local machine.

### 2. Configure Environment
Create a `.env` file in the same directory with your API keys:
```env
GROQ_API_KEY=your_key_here
SERPAPI_API_KEY=your_key_here
```

### 3. Start the System
```bash
docker-compose -f docker-compose.hub.yml up -d
```

The system will automatically pull the images from Docker Hub and start the containers.

---

## 🛠️ Maintenance

### Updating the Application
To deploy a new version:

1. Make changes to your code.
2. Run the deployment script:
   ```cmd
   deploy_to_dockerhub.bat
   ```
3. On your server/user machine, pull the updates:
   ```bash
   docker-compose -f docker-compose.hub.yml pull
   docker-compose -f docker-compose.hub.yml up -d
   ```

---

## 📄 File Reference

- **`deploy_to_dockerhub.bat`**: Script to build and push images.
- **`docker-compose.hub.yml`**: Compose file using Docker Hub images.
- **`.dockerignore`**: Configuration to optimize build size.
- **`DOCKER_HUB_GUIDE.md`**: Detailed manual instructions.
