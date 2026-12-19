# TokenTrail

**The AI scene, decoded.** TokenTrail brings AI news, practical learning, and discovery tools into one calm, focused workspace.

🌐 **Visit TokenTrail:** [Open the live website](https://tokentrail-umber.vercel.app/)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-Proprietary-lightgrey)](#license)

## What you can do

- **Follow AI headlines:** browse focused feeds for research, industry news, developer updates, and more.
- **Learn in short sessions:** read visual AI snippets, save favorites, and keep track of what you have explored.
- **Explore the ecosystem:** discover AI models, tools, and hosting options, with filters for pricing and capabilities.
- **Build an AI learning path:** use the Know AI section to navigate core concepts and topics.
- **Make it yours:** create an account, manage your profile, save content, and review your learning progress.

TokenTrail includes a responsive, static HTML/CSS/JavaScript frontend and a Python API that serves content from PostgreSQL. The backend can refresh editorial content from external feeds and GitHub, and uses OpenRouter for AI-assisted summaries and snippet generation.

## Project layout

```text
TokenTrail/
├── backend/
│   ├── app/
│   │   ├── automation/     # Feed ingestion and snippet generation
│   │   ├── routers/        # FastAPI endpoints
│   │   ├── services/       # Auth, profiles, and AI clients
│   │   └── models/         # SQLAlchemy models
│   ├── migrations/         # Alembic migrations
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── css/
│   ├── js/
│   ├── pages/
│   └── index.html
└── requirements.txt
```

## Run locally

### Requirements

- Python 3.10 or newer
- A PostgreSQL database with the TokenTrail schema
- A Supabase project for authentication
- An OpenRouter API key for AI summaries and snippet generation (optional for browsing existing content)

### Configure the backend

Create `backend/.env` using `backend/.env.example` as a starting point:

```dotenv
SUPABASE_URL=https://YOUR_PROJECT.supabase.co
SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE
OPENROUTER_API_KEY=
OPENROUTER_MODEL=
OPENROUTER_FALLBACK_MODEL=
OPENROUTER_MODELS=
FRONTEND_URL=http://127.0.0.1:5500
```

`DATABASE_URL` is required by the API. Add OpenRouter settings when running AI-powered ingestion or snippet generation. Configure the Supabase authentication redirect URLs for the local frontend origin.

Install dependencies and start the API:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at <http://127.0.0.1:8000>. Interactive endpoint documentation is available at <http://127.0.0.1:8000/docs>; health check: <http://127.0.0.1:8000/health>.

The repository contains incremental Alembic migrations, but no initial schema-creation migration. Point `DATABASE_URL` at a database that already has the TokenTrail tables before starting the API. Apply available migrations from `backend` with:

```powershell
alembic upgrade head
```

### Serve the frontend

In a second terminal, from the repository root:

```powershell
python -m http.server 5500 --directory frontend
```

Open <http://127.0.0.1:5500>. For local development, set the `API_URL` constants in `frontend/js/` to `http://127.0.0.1:8000` and set `FRONTEND_URL` to the origin serving the frontend.

## Content automation

Run these commands from `backend` after configuring the database. The ingestion script refreshes the article feed; the snippet script generates learning content and needs working OpenRouter configuration.

```powershell
python -m app.automation.ingest
python -m app.automation.generate_snippets
```

On Windows, `backend/run_daily.bat` runs both steps in sequence using the backend virtual environment at the repository's configured path. Adjust its paths if you have cloned TokenTrail elsewhere.

## API areas

The FastAPI service exposes endpoints for:

| Area | Prefix |
| --- | --- |
| Authentication and users | `/auth`, `/users` |
| Profiles | `/profiles` |
| Articles and bookmarks | `/articles` |
| Categories and sources | `/categories`, `/sources` |
| Learning snippets | `/snippets` |
| AI models and tools | `/explore` |
| Learning activity and progress | `/progress` |

See the interactive API docs at `/docs` for request schemas and available operations.

## Tech stack

- **Frontend:** HTML, CSS, and vanilla JavaScript
- **Backend:** Python, FastAPI, SQLAlchemy, and Alembic
- **Data:** PostgreSQL, with Supabase authentication
- **AI:** OpenRouter
- **Content sources:** RSS/Atom feeds, GitHub, and Hugging Face

## Contributing

Issues and pull requests are welcome. For a substantial change, open an issue first to discuss the approach. Please keep credentials in `backend/.env`; do not commit secrets.

## License

No open-source license is currently included in this repository. Unless the project owner adds one, all rights are reserved and reuse is not granted by default.

## Join the Trail

If TokenTrail helps you keep up with AI, give the repository a ⭐, open an issue with feedback, or contribute a feature. Structured learning paths and the Know AI/ML course are next on the trail, and ideas for both are welcome.
