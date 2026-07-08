# TalentMatch AI

An AI-Powered Resume Screening & Candidate Ranking System built with FastAPI, PostgreSQL, and Sentence Transformers.

## Tech Stack

- **API**: FastAPI + Uvicorn
- **Database**: PostgreSQL 16 + SQLAlchemy 2.x (async)
- **Migrations**: Alembic
- **AI / NLP**: Sentence Transformers (`all-MiniLM-L6-v2`), spaCy (`en_core_web_sm`)
- **Parsing**: PyMuPDF (PDF), python-docx (DOCX)
- **Export**: Pandas + OpenPyXL
- **Logging**: structlog

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.12+ (for local development)

### Docker (Recommended)

```bash
# 1. Clone and enter the project
git clone <repo-url> talentmatch-ai && cd talentmatch-ai

# 2. Create your environment file
cp .env.example .env
# Edit .env with your preferred values

# 3. Start all services
cd docker && docker-compose up --build
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### Local Development

```bash
# 1. Create virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download AI models
python -m spacy download en_core_web_sm

# 4. Set environment variables
cp .env.example .env && source .env  # or use direnv

# 5. Run migrations
alembic upgrade head

# 6. Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure

```
talentmatch-ai/
├── app/
│   ├── api/          # HTTP routers and middleware
│   ├── config/       # Pydantic settings
│   ├── models/       # SQLAlchemy ORM models
│   ├── schemas/      # Pydantic v2 request/response schemas
│   ├── repositories/ # Data access layer
│   ├── services/     # Business logic / use-case orchestration
│   ├── ai/           # AI pipeline: parse → extract → embed → score
│   ├── infrastructure/ # DB engine, file storage
│   └── utils/        # Logging, pagination helpers
├── alembic/          # Database migrations
├── data/             # skills.json taxonomy
├── docker/           # Dockerfile + docker-compose.yml
├── tests/            # Unit, integration, E2E tests
└── uploads/          # Resume file storage (gitignored)
```

## Running Tests

```bash
# Run all tests with coverage
pytest tests/ --cov=app --cov-report=term-missing

# Unit tests only
pytest tests/unit -v

# Integration tests only
pytest tests/integration -v
```

## API Overview

| Resource | Endpoint |
|---|---|
| Jobs | `POST /api/v1/jobs` |
| Candidates | `POST /api/v1/candidates/upload` |
| Bulk Upload | `POST /api/v1/candidates/upload/bulk` |
| Screenings | `POST /api/v1/screenings` |
| Results | `GET /api/v1/screenings/{id}/results` |
| Export CSV | `GET /api/v1/screenings/{id}/export/csv` |
| Export Excel | `GET /api/v1/screenings/{id}/export/excel` |
| Health | `GET /health` |

Full API documentation available at `/docs` (Swagger UI) or `/redoc`.
