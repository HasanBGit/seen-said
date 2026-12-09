# Security checklist

One list to review a release or a new module against. It rests on the OWASP Top 10:2025, the OWASP cheat sheets for Django and REST, and the Django deployment checklist. Tick an item only after you looked at the code or the running app. Change an item in the same pull request that changes the fact.

## Access control

- [ ] Every view has its own permission class, and a test lists the views that have none
- [ ] Every query on scans, reads or assignments filters by the caller (assigned reader or admin), inside the selector
- [ ] A forbidden object and a missing object return the same answer
- [ ] Admin-only modules (`reference`, `analysis`) are not importable from the radiologist side (`lint-imports`)
- [ ] The blindness test logs in as a radiologist and walks every endpoint
- [ ] A reader cannot read, list or guess another reader's reads, or a scan that is not assigned to them
- [ ] The server picks the next scan. A reader cannot browse back and forth
- [ ] No role comes from the browser. The role is read from the user row on the server

## Input and output

- [ ] Every serializer field has a type and a limit. Free text has `max_length`
- [ ] Every finding id in a read exists in the frozen catalogue, and every finding is answered
- [ ] Responses list named fields. No `__all__`, no model dumps
- [ ] No string-built SQL, no `mark_safe`, no `dangerouslySetInnerHTML` on data from a person
- [ ] Errors show a plain sentence. No stack trace, path or SQL in a response

## Sessions and accounts

- [ ] Secure, HttpOnly, SameSite session and CSRF cookies in prod
- [ ] CSRF middleware on, and the React client sends the token on every write
- [ ] Login is throttled. Invites expire and work once. There is no sign-up page
- [ ] Password validators on. Logout ends the session on the server
- [ ] A session timeout is set

## Uploads and images

- [ ] Size caps set. Type read from the bytes. Random stored names
- [ ] `MEDIA_ROOT` is outside the repo and not served by a static route
- [ ] Images are served by a view that checks the assignment
- [ ] Image parsing has a time and size limit

## Settings and secrets

- [ ] `DEBUG` false, `ALLOWED_HOSTS` set, `DJANGO_SECRET_KEY` from env in prod
- [ ] `python manage.py check --deploy` is clean on the prod settings
- [ ] `.env` is ignored by git. No secret in the repo, a log or CI output
- [ ] CORS is closed or lists one origin, never a wildcard
- [ ] HSTS, nosniff, frame deny and a referrer policy are set. A script policy exists before hosting

## Data and privacy

- [ ] No scan, report text, report label or read is in git, a fixture, a test or a log
- [ ] Seed data is synthetic and says so
- [ ] Exports (CSV, JSON) are admin-only and hold no free text from the report
- [ ] Each dataset's licence was checked before any image is shown to a third party
- [ ] Reads are append-only. Each read stores the catalogue version and the reader

## Dependencies and CI

- [ ] `uv.lock` and `package-lock.json` are committed. Installs use `uv sync --locked` and `npm ci`
- [ ] `pip-audit` and `npm audit` were run, with the result in the pull request
- [ ] Actions are pinned by commit SHA, with a read-only token, no `pull_request_target`
- [ ] No `${{ ... }}` from a person inside a `run:` line

## Hosting (before the first deploy)

- [ ] The database is not open to the internet. Backups are encrypted and restore-tested
- [ ] The app runs as a non-root user behind a proxy that sets the real client address
- [ ] The origin is reachable only through the proxy
- [ ] Alerts exist for spikes of 401, 403, 429 and 5xx
