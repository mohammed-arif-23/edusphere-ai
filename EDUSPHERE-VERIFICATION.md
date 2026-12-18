# EduSphere AI verification

## Confirmed against the running local application

| Workflow | Result |
| --- | --- |
| App startup and database | Health API HTTP 200; dedicated PostgreSQL 18 database authenticated and initialized |
| Model access | Model verification HTTP 200 with response `OK` using the supplied gateway |
| Course planning | Generated beginner and prior-linear-search outlines; advanced review presented a slide, an interactive scene and a quiz |
| Outline review | Confirmation API accepted the advanced outline |
| Scene generation | Beginner course generated a slide and two interactive scenes, including agent roster and teaching actions; scenes were saved to PostgreSQL |
| Course library and classroom | Homepage and prepared course opened in Chrome; the course was persisted and loaded through the normal classroom route |
| Playback | Slide, role, narration text, and audio asset loaded; browser audio playback started successfully |
| Interactive practice | Incorrect half produced corrective feedback; correct decisions found 23 at index 5 after three comparisons |
| Quiz | Three correct answers scored 30/30, and the completed attempt was persisted in PostgreSQL |
| AI short-answer scoring | Correct explanation received 5/5 and relevant feedback from the supplied AI endpoint |
| Reference PDF | Built-in extractor read a one-page text PDF and returned the exact expected sentence |
| Classroom discussion | The director selected teacher and classmate turns; both produced streamed responses. The gateway then rejected additional calls, so a clean conversation ending was not confirmed. |

## Live generation results and gateway limits

The saved beginner course `stage-3NAlOA8yPn5f` and advanced generation run `run-9ELXHvwsvlTBZTTx` were paused by the application after the gateway returned `RATE_LIMITED` (HTTP 429). The gateway reported an approximately 21-hour upstream cooldown. The course library allows retrying a paused run once model access recovers. The prepared binary-search demo is available without live model access; discussion and AI-assisted assessment still require the gateway.

The original upstream test selection run completed with 421 passed, 16 failed, and 19 skipped under concurrent build and server load. The failed test groups cover existing roundtable UI, ChatGPT-plan mocks and paused-run guidance. The new EduSphere demo was separately verified using the running app and Chrome.
