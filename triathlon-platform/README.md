# Triathlon Training Platform

An evidence-based triathlon coaching platform that integrates with [Intervals.icu](https://intervals.icu) to provide personalized training plans, performance analytics, predictive modeling, and AI coaching.

## Features

- **Intervals.icu Integration** — Automatically ingests fitness (CTL/ATL/TSB), workout history, wellness, and power curve data
- **Adaptive Periodization** — Generates multi-week training plans using Base/Build/Peak/Race structure with 3:1 loading patterns
- **Discipline Progression** — Tracks swim/bike/run fitness independently and analyzes progression
- **Predictive Analytics** — Forecasts CTL trajectory, injury risk (ACWR model), and race readiness
- **Recovery Intelligence** — Real-time recovery status based on TSB, HRV, sleep, and wellness signals
- **Goal-Based Planning** — Supports race preparation, FTP development, endurance improvement, pace optimization, recovery management, and injury prevention
- **AI Coach Chatbot** — Claude-powered coaching with live athlete context for training questions, nutrition guidance, and plan modifications
- **Intervals.icu Sync** — Push generated plans directly to your Intervals.icu calendar

## Architecture

```
triathlon-platform/
├── backend/           # FastAPI Python backend
│   ├── main.py
│   ├── config.py
│   ├── services/
│   │   ├── intervals_client.py    # Intervals.icu API wrapper
│   │   ├── athlete_analyzer.py    # PMC, recovery, trends
│   │   ├── periodization_engine.py # Adaptive periodization
│   │   ├── training_plan_generator.py
│   │   ├── performance_forecaster.py  # Predictive analytics
│   │   └── ai_coach.py            # Claude AI chatbot
│   ├── models/        # Pydantic data models
│   ├── api/routes/    # FastAPI route handlers
│   └── utils/
│       └── sports_science.py  # TSS, PMC, VO2max calculations
└── frontend/          # React + TypeScript + Vite
    └── src/
        ├── components/
        │   ├── Dashboard/    # PMC chart, recovery, discipline metrics
        │   ├── TrainingCalendar/  # Plan generator, weekly view
        │   ├── Analytics/    # Trends, forecasts, injury risk
        │   └── AiCoach/      # Chat interface
        └── services/api.ts   # Backend API client
```

## Setup

### Backend

```bash
cd backend
cp .env.example .env
# Edit .env with your API keys

pip install -r requirements.txt
python main.py
# Runs at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Runs at http://localhost:5173
```

### API Keys Required

1. **Intervals.icu API Key** — Found at Intervals.icu → Settings → API
2. **Anthropic API Key** — Required for AI Coach. Get at console.anthropic.com

## Sports Science Methodology

- **PMC (Performance Management Chart)** — CTL (42-day), ATL (7-day), TSB metrics per Coggan/Allen
- **Polarized Training** — 80/20 intensity distribution per Seiler et al.
- **Adaptive Periodization** — 3:1 loading cycles with goal-specific Base/Build/Peak phases
- **ACWR Model** — Acute:Chronic workload ratio injury risk assessment (Gabbett 2016)
- **Zone Distribution** — Coggan 7-zone power model, Heart Rate zones
- **rTSS/sTSS** — Running and swim training stress scores
- **VO2max Estimation** — Cycling W/kg method and Daniels VDOT for running

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /api/v1/athlete/stats` | Full athlete stats with current fitness |
| `GET /api/v1/athlete/fitness-history` | PMC history (CTL/ATL/TSB) |
| `GET /api/v1/athlete/recovery` | Real-time recovery assessment |
| `POST /api/v1/training/generate-plan` | Generate adaptive training plan |
| `POST /api/v1/training/sync-plan` | Push plan to Intervals.icu |
| `GET /api/v1/analytics/performance-summary` | Full performance analysis |
| `GET /api/v1/analytics/injury-risk` | ACWR-based injury risk |
| `POST /api/v1/analytics/predict` | CTL/FTP forecasting |
| `POST /api/v1/chat/message` | AI Coach message |
