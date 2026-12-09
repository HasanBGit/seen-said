---
name: pull-request
description: "Use when you branch, commit, push or open a pull request: branch name, commit message, PR text from the template, squash merge to main."
---

# Branch, commit and pull request

One task, one branch, one draft pull request into `main`. The rules in `CONTRIBUTING.md` apply. This skill is the step by step.

Do not commit, push, open, merge or delete anything unless the person asked you to. Show them the text first, then ask before you send it.

## 1. Branch from `main`

```bash
git fetch origin
git switch -c yourname/SS-12-few-words origin/main
```

The branch has your name, the ticket id (`SS-12`) and a few words, like `hassan/SS-12-reader-worklist`. Never work on `main`.

## 2. Keep it small

One task only. If it grows into a second task, split it. Do not tidy code the task does not touch.

## 3. Check before you commit

Run `make check`. It runs ruff, mypy, pytest, `lint-imports`, ESLint, Vitest and the frontend build. If a check fails, fix it first. If you could not run one, say so in the pull request. The full list is in the `testing` skill.

## 4. Commit

```bash
git add <the files you changed>
git commit -m "feat(SS-12): show the next scan to a reader"
```

- Format: `type(SS-12): what changed`. Types: feat, fix, docs, chore, refactor, test.
- Say what changed, in the present tense, under 70 characters. Add a body only to say why.
- Add files by name. Never `git add .` or `git add -A`: they pick up `.env`, media and local databases.
- No AI co-author line and no AI tool name, unless the user's own instruction says so.

## 5. Push and open a draft

```bash
git push -u origin yourname/SS-12-few-words
gh pr create --base main --draft --title "feat(SS-12): show the next scan to a reader" --body-file pr.md
```

- Open it as a draft early. Mark it ready when `make check` and CI are green.
- The title uses the same format as the commit. We **squash merge**, so the title becomes the commit on `main`.
- Delete the branch after the merge.

## 6. Write the body

The repo fills in `.github/PULL_REQUEST_TEMPLATE.md`. Keep its lines and answer each in plain words.

| Line | What to write |
|---|---|
| What changed and why | What a person sees or the code does now, and the ticket. Not a list of files |
| Tests added or updated | Names of the tests, and the counts you ran |
| `make check` passes | Yes, or what you could not run |
| No scans, report text, reads, keys or real patient data included | Tick only after you looked at the diff |

Add these when they apply:

- A migration: say so, and what it does to existing rows (skill `database-changes`).
- A screen: before and after screenshots, light and dark, made with synthetic data.
- A change near blindness or permissions: name the test that proves it.
- A new dependency: why, and what it adds (skill `supply-chain`).

Write it the way the `writing-style` skill says: short sentences, plain words, no em dashes, nothing you did not do.

## 7. Review

- Answer review comments with a new commit, not a force push.
- Run `pr-reviewer` on your own diff before you ask for a review. It calls `pr-security-gate`.
- Anything touching `.github/`, `.claude/`, `AGENTS.md`, dependencies, migrations or hosting is reviewed by the owner.
