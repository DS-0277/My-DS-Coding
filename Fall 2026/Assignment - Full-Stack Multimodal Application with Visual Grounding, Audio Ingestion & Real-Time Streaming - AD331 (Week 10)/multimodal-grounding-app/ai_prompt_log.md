# AI Prompt and Audit Log

## Step 2 original implementation prompt

The following is the original prompt used to guide the initial draft:

> You are a Principal Full-Stack AI Systems Architect specializing in multimodal vision-language interfaces.
>
> Build a production-grade multimodal system in Python 3.11 using FastAPI and Next.js with React, the App Router, and TypeScript. The system must support visual grounding and real-time Server-Sent Events (SSE) streaming.
>
> Backend requirements:
>
> - Ingest `multipart/form-data` containing an image file in PNG or JPEG format and an optional audio file in WAV, MP3, or WebM format, plus an optional text query.
> - If audio is provided, transcribe it using the OpenAI transcription API.
> - Use Pillow to resize images exceeding 2048x2048 while preserving aspect ratio, convert them to RGB, and Base64-encode them for vision-model ingestion.
> - Call a vision-language model and request structured visual grounding.
> - Ask the model to explain its findings and emit strict tags in this format: `<box label='...' ymin='...' xmin='...' ymax='...' xmax='...' severity='LOW|MED|HIGH' />`.
> - Normalize coordinates from 0 to 1000.
> - Stream incremental text through SSE.
> - Parse completed box tags and emit structured box events.
>
> Frontend requirements:
>
> - Build a Next.js interface with an image drag-and-drop/upload control.
> - Record browser audio with the MediaRecorder API.
> - Provide a text-query fallback.
> - Render the uploaded image responsively.
> - Overlay normalized bounding boxes using SVG or Canvas.
> - Display streaming analysis text as it arrives.
> - Scale coordinates from the normalized 0–1000 range to the displayed image.
>
> Provide clean, modular, typed code across the designated backend and frontend files.

## Step 3 audit findings

The audit checked four common problems. The explanations below use simple language so it is clear what happened and why each fix matters.

### 1. Aspect ratio and coordinate projection

**Status: Defect found — fixed.**

Simple explanation: the AI tells the app where an object is in the picture. The app must draw the box on the actual visible picture, not on the larger frame around it. If there is empty space around the picture, the box can appear in the wrong place.

What was wrong: the first version drew the overlay across the whole container. This could make boxes drift when the image was resized.

What was fixed: `GroundingCanvas` now measures the actual displayed image and puts the overlay only over that image. It measures again whenever the layout changes.

Files reviewed/changed: `frontend/src/components/GroundingCanvas.tsx`.

### 2. Chunked SSE parsing

**Status: Defect found — fixed.**

Simple explanation: the AI sends its answer in small pieces. One piece might end in the middle of a word or box description. The app must wait until it has the complete message before reading it.

What was wrong: the frontend could leave the very last piece unread if the stream ended in an unusual way.

What was fixed: the frontend now joins incoming pieces, supports the two common line-ending styles, and reads the final piece before stopping.

Files reviewed/changed: `frontend/src/lib/sse_client.ts`; the backend buffering logic was reviewed in `backend/src/multimodal_engine.py`.

### 3. Browser WebM audio

**Status: Good — no correction needed.**

Simple explanation: the browser normally records voice as a WebM file. The transcription service needs the correct file type label.

What we checked: the browser sends the recording as `audio.webm`, and the backend labels it as WebM. This is correct.

Result: no correction was needed. The existing handling was kept.

Files reviewed: `frontend/src/components/MediaUploader.tsx` and `backend/src/media_processor.py`.

### 4. Base64 memory overhead

**Status: Defect found — fixed.**

Simple explanation: very large pictures use a lot of computer memory. The app also converts the picture into a format that can be sent to the AI, which uses additional memory.

What was already good: the app makes large images smaller before sending them to the AI.

What was missing: there was no limit on how large an uploaded file could be.

What was fixed: the API now rejects images above 20 MB and audio above 15 MB. The image processor also keeps the longest image edge at 2048 pixels.

Files reviewed/changed: `backend/src/main.py` and `backend/src/media_processor.py`.

