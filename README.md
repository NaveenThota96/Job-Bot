# JobBot Pro - AI-Powered Job Application Automation

A modern, full-stack job application automation platform with AI-powered resume parsing, intelligent job matching, and multi-portal automated applications.

## 🚀 Features

### Core Features
- **AI-Powered Resume Parsing** - Extract skills, experience, education, projects, and more from PDF/DOCX resumes
- **Intelligent Job Matching** - Semantic matching using LLMs (OpenAI, Anthropic, Gemini) with detailed analysis
- **Multi-Portal Automation** - LinkedIn, Indeed, Naukri, Internshala, Glassdoor, Wellfound
- **Automated Applications** - Browser automation with Playwright for seamless applications
- **Real-time Dashboard** - Beautiful analytics, application tracking, and search management
- **Smart Preferences** - Configure desired roles, skills, locations, salary, and auto-apply rules

### AI Capabilities
- **Semantic Matching** - Goes beyond keyword matching to understand role fit
- **Skill Gap Analysis** - Identifies missing skills for each job
- **Cover Letter Generation** - AI-generated tailored cover letters
- **Screening Question Answers** - Automated responses to application questions
- **Match Scoring** - Detailed 0-100% match scores with explanations

### Automation Features
- **Anti-Detection** - Human-like delays, typing patterns, and browser fingerprinting
- **Session Persistence** - Encrypted credential storage with session reuse
- **Daily Limits** - Configurable per-portal daily application caps
- **Error Handling** - Automatic retries, error logging, and failure recovery
- **Real-time Updates** - WebSocket-powered live status updates

## 🏗️ Architecture

```
jobbot-pro/
├── backend/                 # FastAPI Python Backend
│   ├── app/
│   │   ├── api/v1/         # REST API endpoints
│   │   ├── core/           # Configuration, security
│   │   ├── db/             # Database models, migrations
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # Business logic
│   │       ├── resume_parser.py
│   │       ├── ai_matching.py
│   │       ├── portal_adapters.py
│   │       └── job_automation.py
│   └── requirements.txt
│
├── frontend/                # Next.js 14 React Frontend
│   ├── app/                # App Router pages
│   │   ├── dashboard/      # Protected dashboard pages
│   │   ├── login/          # Authentication
│   │   └── register/
│   ├── components/
│   │   ├── ui/             # shadcn/ui components
│   │   └── dashboard/      # Dashboard-specific components
│   ├── lib/
│   │   ├── api.ts          # Axios API client
│   │   ├── store.ts        # Zustand state management
│   │   └── utils.ts        # Utility functions
│   └── types/              # TypeScript types
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **SQLAlchemy 2.0** - Async ORM with PostgreSQL/SQLite
- **Playwright** - Browser automation
- **OpenAI/Anthropic/Gemini** - LLM integration
- **Pydantic** - Data validation
- **Alembic** - Database migrations
- **Celery + Redis** - Background task processing

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **shadcn/ui** - Beautiful, accessible components
- **Zustand** - Lightweight state management
- **React Hook Form + Zod** - Form handling
- **Recharts** - Data visualization
- **Lucide React** - Beautiful icons

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (optional, SQLite works for development)
- Redis (for background tasks)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Copy environment file
cp .env.example .env
# Edit .env with your API keys

# Initialize database
python -c "from app.db.base import init_db; import asyncio; asyncio.run(init_db())"

# Run development server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Run development server
npm run dev
```

### Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🔧 Configuration

### Required API Keys
At least one LLM provider is required for AI matching:
- **OpenAI** - GPT-4o-mini (recommended for cost/performance)
- **Anthropic** - Claude 3.5 Sonnet (best quality)
- **Google Gemini** - Gemini 1.5 Pro (free tier available)

### Portal Credentials
Credentials can be added per-user through the UI, or set as defaults in `.env`:
- LinkedIn
- Indeed
- Naukri
- Internshala
- Glassdoor
- Wellfound

## 📱 Usage Guide

### 1. Upload Resume
- Go to **Resume** page
- Drag & drop your PDF or DOCX resume
- AI automatically parses and extracts structured data
- Set as primary resume

### 2. Configure Preferences
- Go to **Settings → Job Preferences**
- Set desired job titles, required/preferred skills
- Configure locations, remote preference, salary range
- Enable auto-apply and set minimum match score

### 3. Add Portal Credentials
- Go to **Credentials** page
- Add login credentials for each job portal
- Test login to verify credentials work

### 4. Start Job Search
- Go to **Search** page
- Review AI-suggested keywords from your resume
- Select portals to search
- Click "Start Search" - AI will find, match, and optionally apply

### 5. Monitor Applications
- **Dashboard** - Overview stats and recent applications
- **Jobs** - All applications with status, match scores, actions
- **Analytics** - Detailed charts and performance metrics

## 🔒 Security

- **Encrypted Credentials** - AES-256 encryption for stored passwords
- **JWT Authentication** - Secure token-based auth
- **CORS Protection** - Configurable allowed origins
- **Rate Limiting** - Per-portal daily application caps
- **No Plain Text** - Passwords never stored in plain text

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm test
```

## 📦 Deployment

### Docker (Recommended)
```bash
# Build and run with docker-compose
docker-compose up -d
```

### Manual Deployment
1. Set production environment variables
2. Run database migrations: `alembic upgrade head`
3. Build frontend: `npm run build`
4. Run with Gunicorn: `gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker`
5. Use nginx as reverse proxy
6. Set up SSL certificates

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [shadcn/ui](https://ui.shadcn.com/) for beautiful components
- [Playwright](https://playwright.dev/) for browser automation
- [FastAPI](https://fastapi.tiangolo.com/) for the amazing framework
- [Next.js](https://nextjs.org/) for the React framework

---

**JobBot Pro** - Making job applications effortless with AI 🤖