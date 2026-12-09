---
name: onboarding
description: "Day-one setup for a new person: tools, make setup, make dev, the checks, a first change. Run by hand with /onboarding."
disable-model-invocation: true
---

# Onboarding

Goal: by the end the app runs on your machine with synthetic data, `make check` is green, and you made one small change. Nobody works against a hosted system or real data, ever.

You need Python 3.12, [uv](https://docs.astral.sh/uv/), a current Node LTS with npm, `make`, git and the GitHub CLI (`gh`).

## Step 1. Know the project

Read, in this order:

1. `README.md`: what SeenSaid studies, the design table, the layout.
2. `docs/architecture.md`: the modules and the rules that CI enforces.
3. `AGENTS.md`: the rules for people and AI tools.
4. `docs/metric.md`: how reads are compared with report labels, once it is written.

**Check:** you can say why a radiologist's screen must never hold the report, the indication or the other reader's answers, and which test proves it.

## Step 2. Set up

```bash
cp .env.example .env
make setup
```

`.env` stays on your machine and is never committed. The defaults use a local SQLite database and a media folder outside git.

**Check:** `make setup` ends without an error. You needed no key from anyone.

## Step 3. Run the checks

```bash
make check
```

It runs ruff, mypy, pytest, `lint-imports`, ESLint, Vitest and the frontend build.

**Check:** all of it passes. If something fails on a fresh checkout, say so before you change anything.

## Step 4. Run the app

```bash
make dev
```

Open the address it prints. Log in with the synthetic users from the seed (see the README). Data in the local database is fake. Never copy real scans, report text or reads in.

**Check:** the page loads with no error. A radiologist account sees a worklist and a scan. An admin account sees the analysis.

## Step 5. Make a first change

1. Pick something tiny, like a label on a screen.
2. Find it: `grep -rn "the text" frontend/src backend/apps`.
3. Edit it. The browser refreshes by itself.
4. If it has logic, add or update a test.
5. Run `make check` again.

**Check:** you see your change in the browser and the checks are still green.

## Step 6. Open a pull request

Follow the `pull-request` skill: branch `yourname/SS-12-few-words`, commit `type(SS-12): ...`, open a draft into `main`.

## Then read

1. `structure`, so you know where things go, and `django-modules` before you touch the backend.
2. `security`, because every change touches access.
3. `guardrails`, before you touch anything that reaches past your machine.
4. The skill that matches your first task.

## Stuck?

Ask the owner with the command you ran and the last lines of its output.
