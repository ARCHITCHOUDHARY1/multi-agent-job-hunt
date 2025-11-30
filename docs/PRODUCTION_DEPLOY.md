# Production Deployment Guide

## 🚀 **Production-Ready Architecture**

Your Multi-Agent Job Hunt System is now configured for production deployment with:

- ✅ **Scalability** - Docker containers with resource limits
- ✅ **Security** - Rate limiting, CORS, security headers
- ✅ **Performance** - Redis caching, GZip compression
- ✅ **Reliability** - Health checks, auto-restart
- ✅ **Load Balancing** - Nginx reverse proxy
- ✅ **Monitoring** - Structured logging

---

## 📦 **Architecture Overview**

```
                    Internet
                        ↓
                  [Nginx (Port 80)]
                   Load Balancer
                  Rate Limiting
                  Compression
                        ↓
        ┌───────────────┴───────────────┐
        ↓                               ↓
[FastAPI Backend x4]          [Gradio Frontend]
   (Port 8000)                  (Port 7860)
   Gunicorn Workers
        ↓
   [Redis Cache]
   (Port 6379)
        ↓
   [ChromaDB]
   (Vector Store)
```

---

## 🐳 **Docker Deployment**

### **Prerequisites:**
- Docker & Docker Compose installed
- 4GB+ RAM available
- Ports 80, 443, 6379, 7860, 8000 available

### **Step 1: Environment Setup**

Create `.env` file with your API keys:
```bash
GROQ_API_KEY=your_groq_api_key
HUGGINGFACE_API_KEY=your_hf_key
SERPAPI_KEY=your_serpapi_key
```

### **Step 2: Build & Deploy**

```bash
# Build containers
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### **Step 3: Scale Services**

```bash
# Scale backend workers
docker-compose up -d --scale backend=4

# Scale frontend instances
docker-compose up -d --scale frontend=2
```

---

## 🔒 **Security Features**

### **1. Rate Limiting**
- API: 10 requests/second/IP
- UI: 30 requests/second/IP
- Configurable in `nginx.conf`

### **2. Security Headers**
- X-Frame-Options: SAMEORIGIN
- X-Content-Type-Options: nosniff
- X-XSS-Protection: enabled
- Referrer-Policy: no-referrer-when-downgrade

### **3. CORS Policy**
- Configured in FastAPI
- Restrict origins in production

### **4. API Key Authentication** (Optional)
Uncomment in `src/api_production.py`:
```python
async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != settings.api_key:
        raise HTTPException(401, "Invalid API key")
```

---

## ⚡ **Performance Optimizations**

### **1. Redis Caching**
- Caches frequent queries
- 5-minute default expiry
- LRU eviction policy
- 512MB memory limit

### **2. GZip Compression**
- Compresses responses >1KB
- Reduces bandwidth by 70%+
- Faster page loads

### **3. Connection Pooling**
- 32 keepalive connections
- Reduced latency
- Better resource usage

### **4. Worker Processes**
- 4 Gunicorn workers
- Auto-restart on failure
- Load distributed

---

## 📊 **Monitoring & Logs**

### **View Logs:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f nginx

# Log files
./logs/access.log
./logs/error.log
```

### **Health Checks:**
```bash
# Backend health
curl http://localhost/api/health

# Check all containers
docker-compose ps

# Resource usage
docker stats
```

### **Metrics Endpoint:**
```bash
curl http://localhost/api/metrics
```

---

## 🌐 **DNS & SSL Setup**

### **Step 1: Point Domain**
Point your domain to your server IP:
```
A Record: @ → your_server_ip
A Record: www → your_server_ip
```

### **Step 2: Get SSL Certificate**
```bash
# Install certbot
apt-get install certbot

# Get certificate
certbot certonly --standalone -d yourdomain.com

# Copy to nginx
mkdir -p ssl
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ssl/cert.pem
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ssl/key.pem
```

### **Step 3: Enable HTTPS**
Uncomment HTTPS section in `nginx.conf` and restart:
```bash
docker-compose restart nginx
```

---

## 🔧 **Maintenance**

### **Update Services:**
```bash
# Pull latest changes
git pull

# Rebuild
docker-compose build

# Rolling update (zero downtime)
docker-compose up -d --no-deps --build backend
docker-compose up -d --no-deps --build frontend
```

### **Backup Data:**
```bash
# Backup ChromaDB
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz chroma_data/

# Backup Redis
docker exec jobhunt_redis redis-cli BGSAVE
```

### **Clean Up:**
```bash
# Remove stopped containers
docker-compose down

# Remove all (including volumes)
docker-compose down -v

# Clean system
docker system prune -a
```

---

## 📈 **Scaling Guide**

### **Horizontal Scaling:**
```bash
# Add more backend workers
docker-compose up -d --scale backend=8

# Add more frontend instances
docker-compose up -d --scale frontend=4
```

### **Vertical Scaling:**
Adjust resource limits in `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      cpus: '4'
      memory: 8G
```

### **Load Balancer:**
Nginx automatically distributes load across all instances.

---

## 🚨 **Troubleshooting**

### **Backend not responding:**
```bash
# Check logs
docker-compose logs backend

# Restart service
docker-compose restart backend

# Check health
curl http://localhost:8000/health
```

### **Redis connection failed:**
```bash
# Check Redis
docker-compose logs redis

# Test connection
docker exec jobhunt_redis redis-cli ping
```

### **High memory usage:**
```bash
# Check resource usage
docker stats

# Adjust limits in docker-compose.yml
```

### **Port conflicts:**
```bash
# Check port usage
netstat -tuln | grep :8000

# Change ports in docker-compose.yml
```

---

## 🎯 **Production Checklist**

Before going live:

- [ ] Update `.env` with production API keys
- [ ] Configure CORS allowed origins
- [ ] Enable API key authentication
- [ ] Set up SSL certificates
- [ ] Configure domain DNS
- [ ] Set up monitoring/alerts
- [ ] Configure backup schedule
- [ ] Test failover scenarios
- [ ] Load test the system
- [ ] Review security headers
- [ ] Set up log rotation
- [ ] Configure firewall rules

---

## 📞 **Support & Resources**

### **Documentation:**
- FastAPI: https://fastapi.tiangolo.com
- Docker: https://docs.docker.com
- Nginx: https://nginx.org/en/docs

### **Monitoring Tools:**
- Grafana + Prometheus
- DataDog
- New Relic
- Sentry (for errors)

---

## 🎊 **You're Production Ready!**

Your system is now:
- ✅ Scalable (horizontal & vertical)
- ✅ Secure (rate limits, headers, CORS)
- ✅ Fast (caching, compression, pooling)
- ✅ Reliable (health checks, auto-restart)
- ✅ Monitored (logs, metrics, health)

**Access your system:**
- Frontend: http://your-domain.com
- API: http://your-domain.com/api
- Docs: http://your-domain.com/api/docs

---

**🚀 Deploy with confidence!**
