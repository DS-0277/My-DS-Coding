# Multimodal Grounding App

Full-stack assignment project for visual grounding, audio ingestion, and real-time streaming.

## Project layout

- `backend/`: FastAPI service for media processing and multimodal orchestration.
- `frontend/`: Next.js App Router interface for uploads, streaming output, and visual annotations.
- `ai_prompt_log.md`: AI-generation prompt, audit findings, and refactoring notes.
- `video-walkthrough.md`: Local demo, QA, and recording instructions.

## Docker Compose setup

Docker Compose runs the FastAPI backend and Next.js frontend together.

1. Make sure `backend/.env` contains `OPENAI_API_KEY`.
2. From the project root, build and start both services:

```bash
docker compose up --build
```

3. Open the frontend at [http://localhost:3000](http://localhost:3000).
4. The backend health endpoint is available at [http://localhost:8000/health](http://localhost:8000/health).
5. Stop the services with `Ctrl+C`, or run:

```bash
docker compose down
```

The frontend container is configured to call the backend at `http://localhost:8000`, which is the browser-visible host address.

