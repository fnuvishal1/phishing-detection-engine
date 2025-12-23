# Deployment Guide

## 🚀 Production Deployment Options

### Option 1: Docker Deployment (Recommended)

#### 1. Create Dockerfile for Backend
```dockerfile
# backend/Dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

#### 2. Create Dockerfile for Frontend
```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
```

#### 3. Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - FRONTEND_URL=http://localhost
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped
```

**Deploy:**
```bash
docker-compose up -d
```

---

### Option 2: Cloud Platform Deployment

#### AWS Elastic Beanstalk

**Backend:**
```bash
cd backend
eb init -p python-3.9 phishing-triage-api
eb create phishing-triage-prod
eb deploy
```

**Frontend (S3 + CloudFront):**
```bash
cd frontend
npm run build
aws s3 sync dist/ s3://your-bucket-name
aws cloudfront create-invalidation --distribution-id YOUR_DIST_ID --paths "/*"
```

#### Heroku

**Backend:**
```bash
cd backend
heroku create phishing-triage-api
git push heroku main
```

**Frontend:**
```bash
cd frontend
npm run build
# Deploy to Netlify, Vercel, or Heroku
```

#### Google Cloud Platform

**Backend (Cloud Run):**
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/phishing-api
gcloud run deploy --image gcr.io/PROJECT_ID/phishing-api --platform managed
```

**Frontend (Firebase Hosting):**
```bash
cd frontend
npm run build
firebase deploy
```

---

## 🔒 Production Security Checklist

### Backend Security

- [ ] Enable HTTPS only (no HTTP)
- [ ] Set CORS to specific frontend domain (not *)
- [ ] Add rate limiting (Flask-Limiter)
- [ ] Implement API authentication (JWT tokens)
- [ ] Add input sanitization (prevent XSS/injection)
- [ ] Enable CSRF protection
- [ ] Set security headers (Helmet equivalent)
- [ ] Use environment variables for secrets
- [ ] Enable logging and monitoring
- [ ] Implement request validation

**Example Rate Limiting:**
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/api/analyze', methods=['POST'])
@limiter.limit("20 per minute")
def analyze_email_endpoint():
    # ...
```

### Frontend Security

- [ ] Content Security Policy (CSP)
- [ ] HTTP Strict Transport Security (HSTS)
- [ ] X-Content-Type-Options: nosniff
- [ ] X-Frame-Options: DENY
- [ ] Sanitize user input before display
- [ ] Use HTTPS for all API calls
- [ ] Implement authentication UI
- [ ] Add session timeout
- [ ] Validate all API responses

---

## 📊 Monitoring & Logging

### Backend Logging

**Structured Logging:**
```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler('logs/api.log', maxBytes=10000000, backupCount=5)
handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
))
app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)
```

### Metrics to Track

1. **Performance Metrics**
   - Analysis response time (p50, p95, p99)
   - API request rate (requests/sec)
   - Error rate (4xx, 5xx responses)

2. **Security Metrics**
   - Total emails analyzed
   - Phishing detection rate
   - False positive rate (requires feedback)
   - Top detected indicators

3. **Business Metrics**
   - Analyst time saved
   - Threat types distribution
   - Peak usage hours

### Integration with Monitoring Tools

**Datadog:**
```python
from datadog import initialize, statsd

initialize(api_key='YOUR_KEY')

@app.route('/api/analyze', methods=['POST'])
def analyze_email_endpoint():
    statsd.increment('email.analyzed')
    statsd.histogram('email.analysis_time', analysis_time_ms)
    # ...
```

**Prometheus:**
```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)
```

---

## 🔧 Environment Configuration

### Production Environment Variables

**Backend (.env):**
```bash
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your-production-secret-key

# CORS
FRONTEND_URL=https://your-frontend-domain.com

# LLM API (if using real integration)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4

# Database (if implemented)
DATABASE_URL=postgresql://user:password@host:5432/db

# Redis (if implemented)
REDIS_URL=redis://redis-host:6379/0

# Rate Limiting
RATE_LIMIT=1000 per hour

# Logging
LOG_LEVEL=INFO
SENTRY_DSN=https://...@sentry.io/...
```

**Frontend (.env.production):**
```bash
VITE_API_URL=https://api.your-domain.com
```

---

## 🧪 Pre-Deployment Testing

### Backend Tests
```bash
cd backend
pytest tests/

# Load testing
pip install locust
locust -f tests/load_test.py
```

### Frontend Tests
```bash
cd frontend
npm run build
npm run preview

# Check bundle size
npm run build -- --mode production
```

---

## 📈 Scaling Strategies

### Horizontal Scaling

**Load Balancer Configuration (Nginx):**
```nginx
upstream backend_servers {
    server backend1:5000;
    server backend2:5000;
    server backend3:5000;
}

server {
    listen 80;
    location /api/ {
        proxy_pass http://backend_servers;
    }
}
```

### Caching Strategy

**Redis Caching:**
```python
import redis
import hashlib

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def analyze_email(email_data):
    # Create cache key from email hash
    email_hash = hashlib.md5(
        (email_data['headers'] + email_data['body']).encode()
    ).hexdigest()
    
    # Check cache
    cached = redis_client.get(email_hash)
    if cached:
        return json.loads(cached)
    
    # Perform analysis
    result = perform_analysis(email_data)
    
    # Cache result (24 hour TTL)
    redis_client.setex(email_hash, 86400, json.dumps(result))
    
    return result
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Backend Tests
        run: |
          cd backend
          pip install -r requirements.txt
          pytest
      
      - name: Run Frontend Tests
        run: |
          cd frontend
          npm install
          npm run build

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy Backend
        run: |
          # Deploy to your platform
          
      - name: Deploy Frontend
        run: |
          # Deploy frontend
```

---

## 📦 Backup & Recovery

### Database Backups (if implemented)
```bash
# Automated daily backup
0 2 * * * pg_dump phishing_db > /backups/db_$(date +\%Y\%m\%d).sql
```

### Configuration Backups
- Store environment configs in secure vault (AWS Secrets Manager, HashiCorp Vault)
- Version control all infrastructure-as-code
- Document recovery procedures

---

## 🎯 Post-Deployment Checklist

- [ ] Verify health check endpoint responds
- [ ] Test analysis endpoint with sample data
- [ ] Confirm error logging is working
- [ ] Check SSL certificate is valid
- [ ] Verify CORS configuration
- [ ] Test rate limiting
- [ ] Monitor performance metrics
- [ ] Set up alerting (Slack, PagerDuty)
- [ ] Document API endpoints
- [ ] Create runbook for common issues

---

## 🆘 Troubleshooting

### Common Issues

**Issue: CORS errors in production**
```python
# Update backend/app.py
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://your-frontend-domain.com"]
    }
})
```

**Issue: High response times**
- Enable Redis caching
- Add database indexes
- Use CDN for frontend assets
- Optimize LLM prompts

**Issue: Rate limit exceeded**
```python
# Increase limits for authenticated users
@limiter.limit("1000 per hour", exempt_when=lambda: is_authenticated())
```

---

## 📞 Support & Maintenance

### Weekly Tasks
- Review error logs
- Check performance metrics
- Update threat intelligence rules

### Monthly Tasks
- Update dependencies
- Review false positive reports
- Optimize detection rules
- Security audit

### Quarterly Tasks
- Penetration testing
- Disaster recovery drill
- Cost optimization review
- Feature prioritization
