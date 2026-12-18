# EduSphere AI · Project 05

This classroom is based on OpenMAIC, licensed under the MIT license. It uses the original generation pipeline, browser classroom, discussion director, persistence, and quiz engine. EduSphere adds project branding and a prepared binary-search demonstration.

## Use the classroom

1. Double-click `start-edusphere.command` (Mac) or open http://127.0.0.1:3105 if the server is already running.
2. Choose **Try binary search demo** to open a prepared lesson. It includes locally prepared slide audio and narration text, classroom roles, three choice questions and an interactive midpoint exercise. Select a browser-native voice in Settings for speech without a separate speech API.
3. For a freshly generated course, type a goal such as *Teach binary search to a beginner. Include a sorted-list example, one interactive midpoint activity and a short quiz.* Attach reference material with the paperclip if desired. Review and confirm the draft outline in the generation preview.
4. During playback, ask *Why does binary search require a sorted list?* in the discussion panel. The model-backed director chooses which classroom agent speaks and may produce supported whiteboard actions.
5. Try the practice, submit the quiz, then generate a second lesson for someone who already understands linear search.

## Local services

- App: http://127.0.0.1:3105
- Isolated PostgreSQL 18 database: 127.0.0.1:55432, with its cluster under `data/postgres`.
- Model gateway supplied by the project owner: http://127.0.0.1:31415/v1. It must remain running. Server-side model configuration uses `openmaic.yml`; credentials are in the ignored `.env.local` file. The provider catalog lists models and the gateway may rate-limit or return unavailable-model errors. The configured primary is `gpt-oss-120b` with `gpt-oss-20b` fallback. The interactive scene and classroom slots use `mistral-small-3.2-24b` with `gpt-oss-20b` fallback.
- Browser-native speech is available without a paid voice provider. Optional speech, image, video, OCR and search providers can be configured in Settings.

## Developer setup

Node 22.19+ and pnpm 10 are required by upstream. For a fresh copy, install with `corepack pnpm install --frozen-lockfile`. Provide a PostgreSQL connection in `.env.local` and model configuration in `openmaic.yml` (see `openmaic.example.yml`). `npm run build` prepares the production server, and `npm start -- --hostname 127.0.0.1 --port 3105` starts it. This checkout uses a private, loopback-only personal database and server.

For another machine, migrate the database and data directory or provide a fresh database. Configure an API key or local model endpoint accessible from that machine. See upstream `README.md` for shared hosting and access-code configuration.

## Local dictation

On macOS install `brew install openai-whisper ffmpeg`. The launcher starts the local transcription service at `127.0.0.1:31416`; Whisper downloads the multilingual `base` model on first use. In your private `openmaic.yml`, add the following provider and slot to the existing sections:

```yaml
providers:
  local-whisper:
    preset: openai-whisper
    baseUrl: http://127.0.0.1:31416/v1
    apiKey: local-whisper
    models: [whisper-1]
slots:
  asr: local-whisper:whisper-1
```

Restart EduSphere, permit microphone access, click the microphone to record, and click again to transcribe. Audio is processed locally and independent of course-generation API quotas.
