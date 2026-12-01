# Wings: 12-minute presentation structure

2026-11-27

The talk is a startup pitch with one message: Wings is not a single prompt to an LLM. **Generating code is free now. Trusting it is not. In Wings the LLM proposes and code verifies.** It runs about 11:30, which leaves 30 seconds of buffer.

## Running order

The recorded demo locks in 3 minutes. If a rehearsal runs long, cut the other slides, not the demo.

| # | Slide | Minutes | Purpose |
| --- | --- | --- | --- |
| 1 | Hook | 0:45 | A single-prompt app nobody can trust |
| 2 | The problem | 1:15 | The bottleneck is verification, not generation |
| 3 | Our idea: Wings | 1:30 | Black box vs a pipeline with gates checked by code |
| 4 | Demo video | 3:00 | One app from requirements to a change request |
| 5 | Deep dive: verification stack | 2:00 | Every check, and why the LLM can't skip it |
| 6 | Deep dive: traceability and change | 1:30 | Trace matrix, impact, fix loop |
| 7 | How we built it | 1:00 | AI-assisted process, one honest lesson |
| 8 | Close | 0:30 | Limits and the core message again |
| | **Total** | **11:30** | |

## Opening (slides 1 to 3)

The opening sets up one question, "how would you know it works?", and answers it with Wings.

### 1. Hook (0:45)

- Put a single-prompt result on screen: "Build me an expense tracker" gives 400 lines of code that look fine.
- Ask the room: *Does it do what you asked? How would you know?*
- Nobody can answer that. That's the problem we're solving.

### 2. The problem: verification is the bottleneck (1:15)

What goes wrong with a single prompt:

- **No requirements are kept,** so there is nothing to check against.
- **No design,** so you can't tell whether the structure is what you intended.
- **The same model writes the code and the tests.** It grades its own homework.
- **You can't tell what a change breaks.**

The conclusion: the hard part is no longer writing code, it's verifying it.

### 3. Our idea: Wings (1:30)

One diagram, two halves:

- **Left:** prompt, then LLM, then code. A black box.
- **Right:** 7 wings (requirements, design, refinement, code, tests, deployment, maintenance). Each wing hands an artifact to the next, and there is a **gate checked by code** between each pair.

Three ideas to name:

1. Stable trace IDs (`REQ-001`) carried through every artifact.
2. Agents call deterministic tools.
3. The developer approves each step.

## Demo video (slide 4, 3:00)

Record one app from start to finish, and narrate the checks, not the code generation.

1. Describe the app. Requirements appear with their REQ IDs.
2. Choose the diagram kinds. A coverage check flags a requirement that no diagram covers.
3. Generate the code. The drift check compares it with the class diagram.
4. Run the tests for real. Results are shown per requirement.
5. **Inject bugs:** "7 of 8 injected bugs caught." This is the moment the room remembers.
6. Submit a change request. Wings computes the impact from the trace, marks the affected phases as stale, and walks you through redoing them.

Cut the waiting time out of the recording. Code generation should be on screen for a few seconds at most.

## Technical deep dives (slides 5 and 6)

These are the only two technical slides. They show what sits behind the prompt.

### 5. The verification stack (2:00)

This is the main slide. Show each check as a layer and label each one "checked by code, not by the LLM".

| Artifact | Check | How |
| --- | --- | --- |
| Requirements to design | Coverage | Every REQ appears in a diagram |
| Design itself | Consistency | Sequence diagram participants and calls match the class diagram |
| Design and code | Drift | AST comparison in both directions: classes, methods, inheritance |
| Code | Tests | Real pytest run in a sandbox, each test linked to a REQ by name |
| Tests | Mutation testing | Deterministic AST bugs, which tests the tests |
| Deployment | Deploy check and smoke run | Dockerfile and scripts only reference files that exist, and the app actually starts |

Punchline: the agents get these checks as tools while they generate, and code runs every check again afterwards. **A model that skips its tools can't skip the check.**

### 6. Traceability and change (1:30)

- The trace matrix: requirement, diagram, code, test, bugs caught.
- A change request gives a computed impact, so only the affected steps go stale.
- The fix loop: a failing test points to the file and line, and the debugger keeps a memory of earlier fix attempts.
- Optional: a 4-row table, single prompt vs Wings, with a cross or a tick per row.

## Closing (slides 7 and 8)

### 7. How we built it (1:00)

- Claude Code with written rules (CLAUDE.md, a layer test, ADRs), using the mock LLM only.
- One honest lesson that supports the thesis: DeepSeek **ignored its tools when JSON mode was on**. We only found out because the result was checked by code. Verification caught the AI building the verifier.
- Real cost: all 7 wings ran for about 0.08 USD in about 11 minutes.

Open question: check this slide against the assignment sheet in case it asks for more on the process.

### 8. Close (0:30)

- Limits, in one line: generated code is Python only, the sandbox is not a security boundary, and drift ignores associations.
- Repeat the core message as the last sentence.

## Rules for the talk

From the professor's feedback:

- Keep the time. Rehearse with a timer.
- Don't compare with last year's projects.
- Code generation gets a few seconds at most. It isn't what makes us different.
- Keep it to two technical slides (5 and 6) and pitch the rest.
- Say the core message on slides 1, 3 and 8.
