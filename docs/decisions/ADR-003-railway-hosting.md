# ADR-003: One container on Railway, same origin

Status: accepted, 2026-12-17

## Context

The platform is a Django API and a React app. Until now it ran only on a laptop. The owner wants it online at `seen-said.hsnb.site` on Railway, with synthetic data first. The security rules (`.claude/skills/security`) say scans are served only through an authenticated view that checks the assignment, and never as a static route.

## Decision

- **One container, one origin.** A multi-stage `Dockerfile` builds the React app and Django serves it, the API and the admin. Same origin means session cookies and CSRF work with no CORS and no extra trusted origins. WhiteNoise serves the app's files.
- **Postgres** in production, read from `DATABASE_URL`. Production refuses SQLite and refuses to start with a missing variable. Development and tests keep SQLite.
- **Scans on a volume** at `MEDIA_ROOT`, served by `ScanImageView`. The route is the same `/media/scans/<scan id>/<slice>` address the reading screen already receives, so the API and the app did not change. The static media route in development is gone, so development behaves like production.
- **Non-root with a volume.** Railway mounts volumes as root. The entrypoint chowns the volume and drops to the unprivileged user before the server starts. We did not set `RAILWAY_RUN_UID=0`, because that runs the whole server as root.
- **Migrations** run as the host's pre-deploy command, not at container start, so two containers never migrate at once.
- **Accounts** are created with `create_study_user`, which asks for the password at a prompt.
- **New dependencies:** `gunicorn` (the production server), `whitenoise` (serves the app's files) and `psycopg` with its binary build (Postgres driver). Versions are pinned in `uv.lock`.
- **No `railway.toml`.** Railway deprecated it, and new services do not read it. The pre-deploy command, health check and domain are dashboard settings listed in `docs/deploy.md`.

## Alternatives

- **Frontend on a static host and the API elsewhere.** Two origins mean CORS, cross-site cookies and trusted-origin settings, with more ways to get login wrong.
- **Scans in object storage.** Needs a storage library and signed URLs. A volume is enough for a few dozen scans. Revisit if the data grows.
- **Run as root on the volume (`RAILWAY_RUN_UID=0`).** Simpler, but a bug in the app would then run as root.

## Consequences

- The image has to be rebuilt to change the app. That is the normal deploy.
- A volume belongs to one replica, so the app runs as one service. That is enough for the study.
- Where real study data may be stored is not decided here. It is an open point for the owner and the supervisor (`docs/deploy.md`).
- The CI workflow does not build the image yet. Adding that is a workflow change and needs the owner.
