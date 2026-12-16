# Deploy JobBot Pro to Railway

## 🚀 Quick Deploy (Recommended)

### Option 1: Railway Dashboard (Easiest)
1. **Fork/Clone** this repo to your GitHub
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**
3. Select this repository
4. Railway will detect the `Dockerfile` in `backend/` and `frontend/`
5. Add environment variables (see below)
6. Click **Deploy**

### Option 2: Railway CLI
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Deploy backend
railway up --service backend

# Deploy frontend  
railway up --service frontend

# Add databases
railway add postgresql
railway add redis
```

---

## 🔧 Environment Variables

### Required (Backend)
| Variable | Value | Description |
|----------|-------|-------------|
| `SECRET_KEY` | `openssl rand -base64 32` | JWT signing key (32+ chars) |
| `DATABASE_URL` | `postgresql://user:pass@host:5432/db` | **Auto-set by Railway PostgreSQL** |
| `REDIS_URL` | `redis://user:pass@host:6379` | **Auto-set by Railway Redis** |
| `NVIDIA_API_KEY` | `nvidia-...` | Your Nemotron API key |
| `PLAYWRIGHT_HEADLESS` | `true` | Run browser headless |

### Optional (Backend - for better AI matching)
| Variable | Description |
|----------|-------------|
| `OPENROUTER_API_KEY` | Free models fallback (get at openrouter.ai) |
| `OPENAI_API_KEY` | OpenAI GPT-4o-mini |
| `ANTHROPIC_API_KEY` | Anthropic Claude 3.5 |
| `GOOGLE_API_KEY` | Google Gemini |

### Required (Frontend)
| Variable | Value |
|----------|-------|
| `NEXT_PUBLIC_API_URL` | `https://your-backend.railway.app/api/v1` |
| `NEXTAUTH_URL` | `https://your-frontend.railway.app` |
| `NEXTAUTH_SECRET` | Same as `SECRET_KEY` |

---

## 📦 Railway Project Structure

```
railway-project/
├── backend/          # FastAPI service
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
├── frontend/         # Next.js service  
│   ├── Dockerfile
│   ├── package.json
│   └── app/
├── railway.json      # Backend config
├── railway-frontend.json  # Frontend config
└── railway-docker-compose.yml  # Local dev
```

---

## 🗄️ Database Setup

### PostgreSQL (Auto-provisioned)
1. In Railway dashboard → **New** → **Database** → **PostgreSQL**
2. Railway auto-sets `DATABASE_URL` for backend service
3. Run migrations:
   ```bash
   railway run python -c "from app.db.base import init_db; import asyncio; asyncio.run(init_db())"
   ```

### Redis (Auto-provisioned)
1. In Railway dashboard → **New** → **Database** → **Redis**
2. Railway auto-sets `REDIS_URL` for backend service

---

## 🌐 Networking

### Service Communication
- Backend URL: `https://backend-service-name.railway.app`
- Frontend URL: `https://frontend-service-name.railway.app`
- Services communicate via internal DNS: `http://backend:8000`

### CORS Configuration
In `backend/.env` or Railway variables:
```bash
BACKEND_CORS_ORIGINS=["https://frontend-service-name.railway.app", "http://localhost:3000"]
```

---

## 🔐 Playwright on Railway

Railway supports Playwright but needs extra config:

### Backend Dockerfile (already configured)
```dockerfile
RUN pip install --no-cache-dir playwright && \
    playwright install-deps chromium && \
    playwright install chromium
```

### Memory Considerations
- Set Railway service memory to **2GB+** for Playwright
- In Railway dashboard → Service → Settings → Memory

---

## 🚀 Deploy Steps Summary

### 1. Prepare Repository
```bash
git add .
git commit -m "Railway deployment ready"
git push origin main
```

### 2. Create Railway Project
1. Go to [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo**
3. Select your repo

### 3. Configure Services
Railway will detect 2 services:
- `backend` (from `backend/Dockerfile`)
- `frontend` (from `frontend/Dockerfile`)

### 4. Add Databases
- **PostgreSQL** → Connect to `backend` service
- **Redis** → Connect to `backend` service

### 5. Set Environment Variables
**Backend Service Variables:**
```
SECRET_KEY=your-32-char-secret
NVIDIA_API_KEY=your-nvidia-key
PLAYWRIGHT_HEADLESS=true
OPENROUTER_API_KEY=optional
OPENAI_API_KEY=optional
```

**Frontend Service Variables:**
```
NEXT_PUBLIC_API_URL=https://backend.railway.app/api/v1
NEXTAUTH_URL=https://frontend.railway.app
NEXTAUTH_SECRET=same-as-secret-key
```

### 6. Deploy
Click **Deploy** → Wait for builds → Get your URLs!

---

## 🐛 Troubleshooting

### Build Fails
- Check Railway logs for specific errors
- Ensure `requirements.txt` has compatible versions
- Verify `package.json` has correct Node version

### Database Connection
- Use `DATABASE_URL` from Railway PostgreSQL (auto-injected)
- Format: `postgresql://user:pass@host:5432/db`

### Playwright Issues
- Increase memory to 2GB+
- Verify `PLAYWRIGHT_HEADLESS=true`
- Check `playwright install chromium` runs in Dockerfile

### CORS Errors
- Set `BACKEND_CORS_ORIGINS` to frontend URL
- Include both `https://*.railway.app` and `http://localhost:3000`

---

## 💰 Cost Estimate

| Resource | Free Tier | Paid |
|----------|-----------|------|
| Backend (512MB) | ✅ $5 credit/mo | ~$5/mo |
| Frontend (512MB) | ✅ $5 credit/mo | ~$5/mo |
| PostgreSQL | ✅ Included | ~$5/mo |
| Redis | ✅ Included | ~$5/mo |
| **Total** | **~$0-5/mo** | **~$20/mo** |

---

## 📝 Quick Commands

```bash
# View logs
railway logs --service backend

# Run migration
railway run --service backend python -c "from app.db.base import init_db; import asyncio; asyncio.run(init_db())"

# Shell into backend
railway shell --service backend

# Check env vars
railway variables --service backend

# Redeploy
railway up --service backend
```

---

## 🔗 Useful Links

- [Railway Docs](https://docs.railway.app)
- [Railway Dockerfile Guide](https://docs.railway.app/guides/dockerfile)
- [Railway Environment Variables](https://docs.railway.app/guides/variables)
- [Railway Databases](https://docs.railway.app/guides/databases)