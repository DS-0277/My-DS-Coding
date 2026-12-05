# Assignment - Full-Stack Multimodal Application with Visual Grounding, Audio Ingestion & Real-Time Streaming - AD331 (Week 10)

*1. Objective & Overview:*

Modern AI applications are no longer confined to plain text input fields. Production systems demand multimodal perception—the ability to simultaneously ingest high-resolution visual data (diagrams, UI mockups, documents, site photos) and raw audio inputs, ground reasoning directly into pixel coordinates or acoustic intervals, and stream structured, progressive insights to modern user interfaces without client-side freezing.

In this assignment, you will engineer a **full-stack multimodal application**. The system will combine a high-performance **Python backend (FastAPI)** and a modern **React/Next.js frontend**. The backend will ingest image and audio inputs, invoke a Vision-Language Model (VLM) to perform **visual grounding** (predicting normalized 2D bounding boxes `[ymin, xmin, ymax, xmax]` for key regions of interest) alongside an audio transcription/analysis pipeline, and stream structured JSON events via **Server-Sent Events (SSE)**. The Next.js frontend will dynamically render live token text and draw bounding box overlays directly on an HTML5 `<canvas>` over the uploaded image in real time.

**Objective:**

By completing this assignment, you will:

1. **Architect a Dual-Stack Multimodal Pipeline:** Build a decoupled architecture using a Python backend (FastAPI) for media pre-processing, tokenization, and VLM/Audio orchestration, connected to a modern React / Next.js (App Router, TypeScript, Tailwind CSS) frontend.
2. **Implement Spatial Visual Grounding:** Prompt and constrain a Vision-Language Model (e.g., GPT-4o, Claude 3.5 Sonnet, or Gemini 1.5/2.0 Pro/Flash) to identify objects, UI elements, or anomalies and return normalized spatial bounding coordinates `[ymin, xmin, ymax, xmax]` on a `[0,1000]` or `[0.0,1.0]` coordinate scale.
3. **Integrate Audio Perception:** Ingest voice/audio inputs (via microphone recording in the browser), process audio either through an end-to-end multimodal model or a dedicated transcription stage (Whisper API / local faster-whisper), and fuse audio intent with visual analysis.
4. **Stream Structured SSE Events:** Stream real-time analytical tokens alongside structured UI artifacts using Server-Sent Events (`text/event-stream`), avoiding buffered blocking calls.
5. **Render Dynamic Canvas Annotations:** Build a responsive React component that scales and renders SVG/Canvas bounding boxes and labels over uploaded images dynamically as coordinates stream in from the server.
6. **Practice Human-in-the-Loop AI Engineering:** Generate the initial full-stack implementation using an AI coding tool, conduct a thorough audit for image-dimension scaling bugs and streaming serialization memory leaks, execute an automated QA test suite, and deploy the application with an accompanying video walkthrough.

*2. Source Files:* The source files to the assignment are stored in 'multimodal-grounding-app' folder.

*3. YouTube Link:* The explanation is provided via the youtube link as follows: https://youtu.be/wOD80YMoKXo
