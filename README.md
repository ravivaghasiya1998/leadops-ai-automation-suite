# LeadOps AI Automation Suite

LeadOps AI Automation Suite is a portfolio-ready full-stack project for showcasing AI-assisted business workflow automation.

The product simulates a realistic B2B lead-operations workflow:

- intake leads from different channels
- score and qualify them against an ICP
- generate tailored outreach
- simulate CRM sync and follow-up routing
- expose operational metrics through a React dashboard

## Why this project works as a portfolio project

This project demonstrates the type of business automation work companies often need:

- Python backend and business logic
- REST API design
- React dashboard
- async-style operational workflow simulation
- AI-assisted lead qualification and messaging
- clean separation between frontend, API, and domain logic

## Directory tree

```text
leadops-ai-automation-suite
├── backend
│   ├── app.py
│   ├── data
│   │   └── seed.py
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
├── frontend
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

## Backend

The backend is implemented with FastAPI and managed with Poetry.

### Run backend

```bash
cd /workspace/leadops-ai-automation-suite/backend
poetry install
poetry run uvicorn app:app --reload
```

The API starts on `http://localhost:8000`.

You can also start it through `app.py`:

```bash
cd /workspace/leadops-ai-automation-suite/backend
poetry run python app.py
```

### Run backend tests

```bash
cd /workspace/leadops-ai-automation-suite/backend
python3 -m unittest discover -s tests
```

## Frontend

The frontend is a React app prepared for Vite.

### Run frontend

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
- Implemented a Python REST backend with mock integrations for CRM sync and task routing.
- Built a React operations dashboard to inspect leads, workflow runs, and generated outreach.
