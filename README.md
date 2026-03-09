# Primacy AI Marketing & Automation Agent

<div align="center">
  <h3>🚀 AI-Powered Marketing Automation for Primacy Infotech</h3>
  <p>Generate, approve, and publish content across LinkedIn, Instagram, Facebook & blogs — powered by GPT-4o + DALL-E 3</p>
</div>

---

## 🗂 Project Structure

```
c:/digital marketing ai/
├── backend/                      # FastAPI Python backend
│   ├── main.py                   # FastAPI app entry point
│   ├── requirements.txt          # Python dependencies
│   ├── Dockerfile
│   ├── core/
│   │   ├── config.py             # Settings (pydantic-settings)
│   │   ├── security.py           # JWT + password hashing
│   │   └── deps.py               # FastAPI dependencies
│   ├── db/
│   │   ├── session.py            # SQLAlchemy async engine
│   │   └── seed.py               # Admin user seeder
│   ├── models/                   # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── brand.py
│   │   ├── content.py
│   │   ├── schedule.py
│   │   └── trend.py
│   ├── schemas/                  # Pydantic request/response schemas
│   │   ├── auth.py
│   │   └── content.py
│   ├── api/v1/                   # REST API routes
│   │   ├── router.py             # Central router
│   │   ├── auth.py               # Login / register / me
│   │   ├── brand.py              # Brand profile + RAG docs
│   │   ├── topics.py             # Topic suggestions
│   │   ├── content.py            # Content generation + CRUD
│   │   ├── approval.py           # Approve / reject
│   │   ├── schedule.py           # Scheduling + publish history
│   │   ├── analytics.py          # Stats endpoints
│   │   └── settings.py           # Social token config
│   ├── ai_engine/
│   │   ├── rag/indexer.py        # ChromaDB vector store + retrieval
│   │   ├── generators/
│   │   │   ├── text_generator.py # GPT-4o content generation
│   │   │   └── image_generator.py# DALL-E 3 image generation
│   │   ├── prompts/templates.py  # Platform-specific prompts
│   │   └── trends/trend_detector.py # Google Trends + Reddit + DDG
│   └── workers/
│       ├── celery_app.py         # Celery + beat schedule
│       └── tasks/
│           ├── content_tasks.py  # Async content gen + trend refresh
│           └── publish_tasks.py  # LinkedIn / FB / IG publishing
│
├── frontend/                     # Next.js 14 dashboard
│   ├── app/
│   │   ├── layout.tsx            # Root layout + sidebar
│   │   ├── page.tsx              # Dashboard home
│   │   ├── generate/page.tsx     # Content generator
│   │   ├── content/page.tsx      # Content library + approval
│   │   ├── topics/page.tsx       # Topic suggestions
│   │   ├── analytics/page.tsx    # Analytics charts
│   │   └── globals.css           # Dark glassmorphism theme
│   ├── components/layout/Sidebar.tsx
│   ├── lib/
│   │   ├── api.ts                # Axios API client
│   │   └── utils.ts              # Helper utilities
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── Dockerfile
│
├── docker-compose.yml            # All 7 services
├── .env.example                  # Environment template
└── README.md
```

---

## ⚡ Quick Start (Local Development)

### 1. Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- OpenAI API key

### 2. Setup
```powershell
# Clone / open project
cd "c:/digital marketing ai"

# Copy environment config
copy .env.example .env

# Edit .env — at minimum set:
# OPENAI_API_KEY=sk-your-key-here
notepad .env
```

### 3. Launch
```powershell
docker-compose up --build
```

### 4. Access
| Service | URL |
|---|---|
| **Frontend Dashboard** | http://localhost:3000 |
| **Backend API Docs** | http://localhost:8000/docs |
| **Celery Monitor** | http://localhost:5555 |

### 5. Default Login
```
Email:    admin@primacyinfotech.com
Password: Admin@123!
```

---

## 🤖 AI Features

| Feature | Technology |
|---|---|
| Text generation (per platform) | GPT-4o + LangChain |
| Image generation | DALL-E 3 |
| Brand context retrieval | ChromaDB RAG + ada-002 |
| Trend detection | Google Trends + Reddit + DuckDuckGo |
| Task queue | Celery + Redis |
| Publishing | LinkedIn v2 API, Facebook & Instagram Graph API |

---

## 📋 Workflow

```
1. Upload brand docs → RAG indexed into ChromaDB
2. AI refreshes trends daily (6 AM IST)
3. Generate content → GPT-4o + DALL-E 3
4. Reviewer approves in one click
5. Schedule or publish immediately
6. Celery sends to LinkedIn / Facebook / Instagram
```

---

## 🔑 Required API Keys

| Key | Where to get |
|---|---|
| `OPENAI_API_KEY` | platform.openai.com |
| LinkedIn OAuth | developers.linkedin.com |
| Facebook Page Token | developers.facebook.com |
| `SERPAPI_KEY` (optional) | serpapi.com |
| Reddit API (optional) | reddit.com/prefs/apps |

---

## 🚀 Phase 2 Roadmap

- AI video generation for Reels
- Voiceover with ElevenLabs
- YouTube automation
- Multi-tenant SaaS accounts
- Advanced A/B testing
