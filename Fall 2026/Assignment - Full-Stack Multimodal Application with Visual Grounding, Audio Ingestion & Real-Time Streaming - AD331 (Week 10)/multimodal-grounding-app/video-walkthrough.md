# Step 4 Video Walkthrough

## Start the backend

Open a terminal and run:

```bash
cd /Users/sendara/Desktop/multimodal-grounding-app/backend
uv run uvicorn src.main:app --reload --port 8000
```

Keep this terminal running.

## Start the frontend

Open a second terminal and run:

```bash
cd /Users/sendara/Desktop/multimodal-grounding-app/frontend
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) in the browser.

## Demonstrate the application

1. Drag an image into the upload area, or click the area to choose an image.
2. Type or say this request: `Find the damaged areas in the image and show their severity with 2D boxes.`
3. You can also use: `Find any damaged area in this image and rate its severity.`
4. Optionally select **Record voice query** and allow microphone access.
5. Stop recording and show the saved recording status and its transcription appearing in the text-query box.
6. Click **Start multimodal analysis**.
7. Show the analysis text appearing progressively in the live console.
8. Show the audio transcription in the live console if voice input was used.
9. Show the bounding boxes appearing over the image.
10. Hover over a box to display its label, severity, and coordinates.
11. Toggle **Show boxes** off and on.
12. Resize the browser window to demonstrate responsive box positioning.
13. Point out the transcription time, first-token time, and total processing time.

## Run the QA tests

In a terminal, run:

```bash
cd /Users/sendara/Desktop/multimodal-grounding-app/backend
uv run pytest -v
```

The expected result is five passing tests covering image resizing, WebM audio, SSE events, coordinate validation, and responsive coordinate projection.

## Optional Docker Compose demonstration

If demonstrating the packaged version, start both services from the project root:

```bash
cd /Users/sendara/Desktop/multimodal-grounding-app
docker compose up --build
```

Then open [http://localhost:3000](http://localhost:3000). Stop the containers with `Ctrl+C` or:

```bash
docker compose down
```

## Docker command reference

Build images and start both services. Use this after changing source code, dependencies, or Dockerfiles:

```bash
docker compose up --build
```

Start the services using the existing images. Use this for a normal restart when nothing affecting the image changed:

```bash
docker compose up
```

Stop and remove the Compose containers and network. This does not remove the source code or built images:

```bash
docker compose down
```

## Important notes

- Both terminals must remain running during the demonstration.
- The OpenAI API key is stored in `backend/.env` and should never be shown in the recording.
- The browser may ask for microphone permission when voice recording starts.
- A sample image is available at `assets/sample-inspection.png`. It shows a cracked concrete beam and a water-leak stain near a conduit.

