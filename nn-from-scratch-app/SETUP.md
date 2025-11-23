# 🛠️ Setup Guide - Neural Networks Learning Platform

Complete setup instructions for getting the platform running locally or in production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Docker Setup](#docker-setup)
4. [Troubleshooting](#troubleshooting)
5. [Production Deployment](#production-deployment)

---

## Prerequisites

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| Node.js | 18+ | Frontend runtime |
| npm | 9+ | Package management |
| Python | 3.11+ | Backend runtime |
| pip | Latest | Python packages |
| Docker | 20+ | Containerization (optional) |
| Git | Latest | Version control |

### System Requirements

- **OS**: Linux, macOS, or Windows 10+
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 2GB free space
- **Network**: Internet connection for dependencies

---

## Local Development Setup

### Step 1: Clone the Repository

```bash
# Navigate to the app directory
cd nn-from-scratch-app

# Verify structure
ls -la
# You should see: apps/ packages/ infra/ lessons/ tests/ README.md
```

### Step 2: Backend Setup

```bash
# Navigate to API directory
cd apps/api

# Create Python virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi, torch, numpy; print('✓ All packages installed')"
```

### Step 3: Frontend Setup

```bash
# Navigate to web directory
cd apps/web

# Install dependencies
npm install

# Verify installation
npm list --depth=0

# Expected packages: next, react, typescript, tailwindcss, etc.
```

### Step 4: Environment Configuration

```bash
# Copy example env file
cp .env.example .env

# Edit .env file
nano .env  # or use your favorite editor

# Required variables:
NEXT_PUBLIC_API_URL=http://localhost:8000
API_HOST=0.0.0.0
API_PORT=8000
```

### Step 5: Start Backend

```bash
# From apps/api directory (with venv activated)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete

# Test API in another terminal:
curl http://localhost:8000/api/health
# Expected: {"status":"healthy","services":["parser","executor","grader"]}
```

### Step 6: Start Frontend

```bash
# From apps/web directory (in a new terminal)
npm run dev

# You should see:
# ▲ Next.js 14.1.0
# - Local:        http://localhost:3000
# - Ready in 2.3s

# Open browser to http://localhost:3000
```

### Step 7: Verify Everything Works

Open your browser and test:

1. **Homepage** → http://localhost:3000
   - Should show 6 lesson cards
   - Click "Start Learning"

2. **Lesson Page** → http://localhost:3000/lessons/lesson01_problem_exploration
   - Should load lesson content
   - Try running a code block

3. **API Docs** → http://localhost:8000/docs
   - Should show interactive API documentation
   - Try the `/api/health` endpoint

---

## Docker Setup

### Step 1: Install Docker

```bash
# Verify Docker installation
docker --version
docker-compose --version

# Should show Docker 20+ and docker-compose 2+
```

### Step 2: Build and Run

```bash
# From nn-from-scratch-app directory
cd nn-from-scratch-app

# Start all services
docker-compose -f infra/docker-compose.yml up --build

# First build takes 5-10 minutes
# Subsequent starts take ~30 seconds

# You should see:
# ✓ nn-learning-api started
# ✓ nn-learning-web started
```

### Step 3: Access Services

- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Step 4: Stop Services

```bash
# Stop containers
docker-compose -f infra/docker-compose.yml down

# Stop and remove volumes (cleans up data)
docker-compose -f infra/docker-compose.yml down -v
```

---

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

**Problem**: Port 3000 or 8000 is already taken

```bash
# Find process using port
# On macOS/Linux:
lsof -i :3000
lsof -i :8000

# On Windows:
netstat -ano | findstr :3000

# Kill process
kill -9 <PID>
```

**Solution**: Change ports in `.env` file

```bash
# .env
API_PORT=8001
# Then update NEXT_PUBLIC_API_URL=http://localhost:8001
```

#### 2. Module Not Found

**Problem**: Python imports fail

```bash
# Verify Python path
python -c "import sys; print(sys.path)"

# Add packages to path
export PYTHONPATH="${PYTHONPATH}:/path/to/nn-from-scratch-app/packages"
```

#### 3. Frontend Build Errors

**Problem**: Next.js build fails

```bash
# Clear cache
rm -rf apps/web/.next
rm -rf apps/web/node_modules

# Reinstall
cd apps/web
npm install
npm run dev
```

#### 4. Docker Build Fails

**Problem**: Docker build errors

```bash
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker-compose -f infra/docker-compose.yml build --no-cache

# Start fresh
docker-compose -f infra/docker-compose.yml up
```

#### 5. Code Execution Timeout

**Problem**: Code blocks timeout

**Solution**: Increase timeout in `packages/lesson_runtime/sandbox.py`:

```python
def __init__(self, timeout: int = 60):  # Increase from 30 to 60
    self.timeout = timeout
```

### Performance Issues

#### Slow Code Execution

1. **Check Python version**: Use 3.11+ for best performance
2. **Disable debug mode**: Set `DEBUG=False` in production
3. **Enable caching**: Results are cached by default
4. **Reduce visualization complexity**: Lower DPI in plots

#### Slow Page Load

1. **Check network**: API should be on same network
2. **Enable production build**: `npm run build && npm start`
3. **Use CDN**: For static assets in production

---

## Production Deployment

### Option 1: Vercel (Frontend) + Railway (Backend)

#### Deploy Frontend to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Navigate to frontend
cd apps/web

# Deploy
vercel

# Follow prompts, set environment variables:
# NEXT_PUBLIC_API_URL=https://your-api.railway.app
```

#### Deploy Backend to Railway

1. Create new Railway project
2. Connect GitHub repository
3. Set root directory: `apps/api`
4. Add environment variables
5. Deploy

### Option 2: AWS / GCP / Azure

#### Frontend (S3 + CloudFront / Cloud Storage)

```bash
# Build frontend
cd apps/web
npm run build

# Upload to S3
aws s3 sync out/ s3://your-bucket/
```

#### Backend (EC2 / Compute Engine / App Service)

```bash
# SSH to server
ssh user@your-server

# Clone repo
git clone <repo-url>
cd nn-from-scratch-app

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r apps/api/requirements.txt

# Run with gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker apps.api.main:app
```

### Option 3: Self-Hosted with Docker

```bash
# On your server
git clone <repo-url>
cd nn-from-scratch-app

# Production docker-compose
docker-compose -f infra/docker-compose.prod.yml up -d

# Setup nginx reverse proxy
# Point domain to ports 3000 (web) and 8000 (api)
```

### Environment Variables for Production

```bash
# Frontend (.env.production)
NEXT_PUBLIC_API_URL=https://api.yourdomain.com

# Backend
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://yourdomain.com
DEBUG=False
```

---

## Testing Your Setup

Run the test suite to verify everything works:

```bash
# From nn-from-scratch-app directory

# Run all tests
pytest tests/ -v

# Run specific test suites
pytest tests/test_sandbox.py -v
pytest tests/test_notebook_parser.py -v
pytest tests/test_quiz_grader.py -v

# Run with coverage
pytest tests/ --cov=packages --cov-report=html

# View coverage report
open htmlcov/index.html
```

---

## Next Steps

1. **Customize lessons**: Edit notebooks or add new ones
2. **Brand the app**: Update logos, colors, copy
3. **Add analytics**: Integrate Google Analytics or Mixpanel
4. **Setup monitoring**: Use Sentry for error tracking
5. **Enable auth**: Add user authentication (Auth0, Clerk, etc.)

---

## Getting Help

- **Documentation**: See README.md
- **GitHub Issues**: Report bugs or request features
- **Community**: Join discussions

---

**Happy Learning!** 🎓🚀
