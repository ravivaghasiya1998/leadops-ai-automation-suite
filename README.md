# LeadOps AI Automation Suite

LeadOps AI Automation Suite is a portfolio-ready full-stack project for showcasing AI-assisted business workflow automation.

The application models a realistic B2B lead-operations workflow:

- intake leads from different channels
- score and qualify them against an ICP
- generate tailored outreach with an optional OpenAI-backed path
- persist CRM sync, workflow runs, and activity history
- secure the workspace with token-based authentication
- expose operational metrics through a React dashboard

## Stack

- React + Vite frontend
- FastAPI backend
- SQLAlchemy persistence
- PostgreSQL via Docker Compose
- Token-based auth with persisted user sessions
- Optional OpenAI Responses API integration for outreach generation

## Directory tree

```text
leadops-ai-automation-suite
├── backend
│   ├── app.py
│   ├── config.py
│   ├── data
│   │   └── seed.py
│   ├── database.py
│   ├── models
│   │   └── model.py
│   ├── routes
│   │   └── route.py
│   ├── schemas
│   │   └── schema.py
│   ├── services
│   │   └── service.py
│   └── tests
│       ├── test_scoring.py
│       └── test_workflow.py
├── docker-compose.yml
├── frontend
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src
│       ├── App.jsx
│       ├── main.jsx
│       ├── styles.css
│       └── components
│           ├── ActivityFeed.jsx
│           ├── LeadTable.jsx
│           ├── MetricCard.jsx
│           └── WorkflowPanel.jsx
└── README.md
```

## Quick start with Docker

```bash
cd /workspace/leadops-ai-automation-suite
cp .env.example .env
docker compose up --build
```

Services:

- frontend: `http://localhost:5173`
- backend: `http://localhost:8000`
- postgres: `localhost:5432`

Default demo credentials:

- email: `demo@leadops-suite.com`
- password: `DemoPass123!`

## Local backend

```bash
cd /workspace/leadops-ai-automation-suite/backend
poetry install
poetry run uvicorn app:app --reload
```

Environment variables:

- `DATABASE_URL`: defaults to local SQLite for convenience, while Docker Compose uses PostgreSQL
- `AUTH_SECRET`: token-signing secret
- `LLM_PROVIDER`: use `mock`, `openai`, or `azure`
- `OPENAI_API_KEY`: required only when `LLM_PROVIDER=openai`
- `OPENAI_MODEL`: model used for direct OpenAI outreach generation
- `AZURE_OPENAI_API_KEY`: required when `LLM_PROVIDER=azure`
- `AZURE_OPENAI_ENDPOINT`: your Azure OpenAI endpoint, for example `https://your-resource.openai.azure.com/`
- `AZURE_OPENAI_API_VERSION`: Azure API version; defaults to `preview`
- `AZURE_OPENAI_DEPLOYMENT`: your Azure deployment name; this is what the SDK sends as the `model`

## Frontend

```bash
cd /workspace/leadops-ai-automation-suite/frontend
npm install
npm run dev
```

The frontend expects the backend at `http://localhost:8000` by default.

To point it elsewhere:

```bash
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

## Portfolio talking points

- Built a lead-qualification and outreach automation platform for B2B sales operations.
- Designed scoring logic that combines ICP fit, budget, urgency, engagement, and data quality.
- Implemented a FastAPI backend with SQLAlchemy persistence and token-based authentication.
- Added Docker Compose for one-command startup with PostgreSQL, backend API, and frontend app.
- Integrated optional OpenAI- and Azure OpenAI-backed outreach generation with a safe fallback mode when no provider is configured.

## Tests

```bash
cd /workspace/leadops-ai-automation-suite/backend
poetry run python -m unittest discover -s tests
```
