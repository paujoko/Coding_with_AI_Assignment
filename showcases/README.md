# Showcases

Three projects built end to end with Wings, kept as examples for the presentation and the report.

| Folder | Level | Built with | What it shows |
|---|---|---|---|
| `flappy-bird/` | simple | DeepSeek V4.1 Flash (OpenRouter) | A browser game from a one-line prompt, then one change (two-player mode) |
| `split-the-bill-changes/` | medium | Claude Sonnet 5.5 | A web app for shared expenses, then two change requests and a design change carried through every step |
| `court-booking/` | larger | Claude Sonnet 5.5, the change on DeepSeek V4.1 Flash | A club booking system with accounts, waiting lists, admin blocks and live updates, then one change request carried through every step |

Each folder holds two things:

- `program/`: the program as Wings exported it, with code, tests, run scripts and the documents under `docs/wings/`.
- `wings-project/`: the Wings project itself (`project.json`, every artifact revision, `events.jsonl`, `messages.jsonl`). This is the full history: every input, every agent reply, every approval.

Left out on purpose: Python caches, the LLM log and runtime data of the programs.

## Run a program

Python 3.12 or newer, no other packages:

```
cd showcases/flappy-bird/program
python -m flappy
```

```
cd showcases/split-the-bill-changes/program
python -m fairshare
```

```
cd showcases/court-booking/program
python -m courtbooking
```

Then open the address it prints (port 8000, or the next free one). Tests: `python -m pytest tests` (needs pytest).

## Open a project in Wings

1. Copy `wings-project/` to `wings/workspaces/<id>`: `build-me-flappy-bird`, `split-the-bill-changes` or `build-a-court-booking` (the id must match the `id` in `project.json`).
2. Restart the Wings backend. The project shows up in the project list.
3. No folder is linked (the projects were unlinked from the machines they were built on). Under Folder, link one to a new empty folder; Wings then writes the program there.

Opening and reading costs nothing. Any action that runs an agent uses the configured model and costs money.
