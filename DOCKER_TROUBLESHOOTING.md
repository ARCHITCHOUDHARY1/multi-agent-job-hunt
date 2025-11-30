# Docker Container Stuck Issue - Resolution Guide

## Problem
When running `docker-compose up -d --build`, you may encounter:
```
Error response from daemon: cannot stop container: tried to kill container, but did not receive an exit event
```

## Root Cause
This happens when:
1. A Docker container gets stuck in a "stopping" state
2. Docker daemon can't properly kill the container
3. Common on Windows when containers don't respond to SIGTERM/SIGKILL signals

## ✅ Solution (Step-by-Step)

### Step 1: Identify Stuck Containers
```powershell
docker ps -a | Select-String "jobhunt"
```

Look for containers with status like "Exited" or stuck in transition states.

### Step 2: Force Remove Stuck Containers
```powershell
# Replace <container_id> with actual IDs from step 1
docker rm -f <container_id1> <container_id2>
```

Example:
```powershell
docker rm -f b867eaff2ff7 031a6603ae9a
```

### Step 3: Restart Services
```powershell
docker-compose up -d
```

### Step 4: Verify Status
```powershell
docker-compose ps
```

All containers should show "Up" status.

## Alternative Solutions

### Option 1: Restart Docker Desktop
1. Right-click Docker Desktop icon in system tray
2. Select "Restart"
3. Wait for Docker to fully restart
4. Run `docker-compose up -d`

### Option 2: Clean All Stopped Containers
```powershell
docker container prune -f
docker-compose up -d
```

### Option 3: Nuclear Option (Full Reset)
⚠️ **WARNING**: This removes ALL containers, volumes, and images!
```powershell
docker-compose down -v
docker system prune -af
docker-compose up -d --build
```

## Prevention Tips

### 1. Use Proper Shutdown
Always use:
```powershell
docker-compose down
```
Instead of forcefully killing containers.

### 2. Regular Cleanup
Weekly cleanup:
```powershell
docker system prune -f
```

### 3. Graceful Restarts
For single service:
```powershell
docker-compose restart backend
```

For rebuild:
```powershell
docker-compose stop backend
docker-compose rm -f backend
docker-compose up -d --build backend
```

## Quick Fix Commands

### One-Liner: Clean and Restart
```powershell
docker-compose down; docker container prune -f; docker-compose up -d
```

### Check Specific Container Logs
```powershell
docker logs jobhunt_backend --tail 50
docker logs jobhunt_frontend --tail 50
```

### Force Restart All Services
```powershell
docker-compose down -v
docker volume prune -f
docker-compose up -d
```

## Health Verification

After fixing, verify all services:

```powershell
# Check all containers running
docker ps

# Check backend health
curl http://localhost:8000/health

# Check frontend
curl http://localhost/

# Check logs for errors
docker-compose logs --tail=50
```

## Expected Output

After successful fix:
```
NAME               STATUS
jobhunt_backend    Up X minutes (healthy)
jobhunt_frontend   Up X minutes
jobhunt_redis      Up X minutes (healthy)
jobhunt_nginx      Up X minutes
```

## Common Issues

### Issue: "Cannot connect to Docker daemon"
**Solution**: Start Docker Desktop

### Issue: "Port already in use"
**Solution**: 
```powershell
netstat -ano | findstr ":8000"
# Kill the process using the port, or change the port in docker-compose.yml
```

### Issue: Container exits immediately
**Solution**: Check logs
```powershell
docker logs <container_name>
```

## When to Restart Docker Desktop

Restart Docker Desktop if:
- Multiple containers stuck
- `docker ps` hangs or is slow
- Docker commands timeout
- After Windows updates

## Production Note

In production, use:
- Docker Swarm or Kubernetes for orchestration
- Health checks and auto-restart policies
- Monitoring tools to detect stuck containers
- Proper logging and alerting

---

**Status**: Issue resolved ✅
**Services**: All running normally
**Action Taken**: Force removed stuck containers, restarted backend
