# Session 2026-12-11 s18: the showcase Dockerfiles built for real

- **Who:** Paul, Claude Code (Opus 5.5)
- **When:** morning (local time)
- **Commits:** this commit

## Goal

Check the project against the grading criteria before the submission. Wings never runs Docker, so the generated Dockerfiles had never been built.

## Human prompts (verbatim)

> wie weit bist du gekommen, was muss ich machen und wie muss ich das abgeben?als zip folder? Wie gut sind die cases? kannst du bitte auch schauen ob wir nun alle kriterien erfüllt haben?

## What was done

| Time | Step | By | Result |
|---|---|---|---|
| morning | `docker build` and `docker run -p` for the three showcase programs (base image `python:3.12-slim` already on the machine), `GET /` from the host and inside each container; containers and images removed afterwards | Claude Code | Flappy Bird and court booking: 200 from the host. Split the bill: 200 inside the container, no answer on the published port |
| morning | Showcase READMEs and the root README's known limits updated with the result | Claude Code | |

## Problems and how they were found

| Problem | Found by | Fix |
|---|---|---|
| Split the bill listens on 127.0.0.1 only, so its container cannot be reached through `-p` on Windows and macOS | building and running the image | none in the program; its own `DEPLOY.md` already says to use `--network host` (Linux) or the start scripts. Recorded as a limit: Wings' deployment check never builds the image, so it cannot see this |

## Verification

- Docker 28.5.1 on Windows; see the table above.

## Numbers

- No model calls.

## Open after this session

- Wings' deployment check could run `docker build` and a container smoke test when Docker is present.
