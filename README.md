# AI Career Mentor MVP

AI Career Mentor is an MVP for a conversational career coach that helps users:

- discover and clarify their target role
- synthesize a structured professional profile
- identify skill gaps
- generate a weekly growth roadmap
- practice interview answers with actionable feedback

The app uses a React frontend and a Python backend, with all mentor reasoning coming from OpenRouter.

## Stack

- Frontend: React + TypeScript + Vite
- Backend: Python + FastAPI
- AI backend: OpenRouter

## Project Structure

- [`frontend/`](./frontend): Vite React app
- [`backend/`](./backend): FastAPI API and OpenRouter orchestration

## How It Works

The frontend sends user messages to the FastAPI backend.

The backend:
- stores session state in memory
- sends the conversation and current structured state to OpenRouter
- asks the model to return strict JSON for:
  - assistant message
  - profile
  - gap analysis
  - roadmap
  - interview prompt

Interview review is also generated through OpenRouter from the backend.

## Prerequisites

- Python 3.11+
- Node.js 18+
- an OpenRouter API key

## Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENROUTER_API_KEY=your_key_here
export OPENROUTER_MODEL=openai/gpt-4.1-mini
uvicorn app.main:app --reload
```

The backend runs on `http://127.0.0.1:8000`.

Optional metadata headers:

```bash
export OPENROUTER_SITE_URL=http://localhost:5173
export OPENROUTER_APP_NAME="AI Career Mentor MVP"
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://127.0.0.1:5173`.

If your backend URL changes, set:

```bash
export VITE_API_BASE_URL=http://127.0.0.1:8000
```

## API Endpoints

- `POST /session/start`
- `POST /chat`
- `POST /interview/review`
- `GET /health`

## Notes

- Sessions are stored in memory, so restarting the backend resets them.
- The runtime flow has no local heuristic fallback.
- CORS is configured for local frontend development on `localhost` and `127.0.0.1`.

## Next Steps

- add persistent session storage
- add authentication
- improve prompt design and evaluation
- support saved roadmaps and chat history
