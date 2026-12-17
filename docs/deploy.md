# Hosting SeenSaid

The repo is ready to run on [Railway](https://railway.com) as one service plus a Postgres database and a volume, at **https://seen-said.hsnb.site**. This page lists what the owner sets up there. Nothing in the repo reaches a hosted system. Creating the project, the variables, the volume and the DNS records is the owner's step (see `AGENTS.md`, rule 1).

**Real scans, reports and reads do not go online yet.** First host the synthetic demo only. Real study data goes online after the owner and the supervisor approve where it may be stored (see "Before real data" below).

## What runs

One container built from the `Dockerfile`:

- The React app is built in the first stage. Django serves it, the API and the admin from one origin, so cookies and CSRF need no extra setup.
- `gunicorn` runs `config.wsgi` with the settings in `config/settings/prod.py`. WhiteNoise serves the app's files.
- The entrypoint starts as root only to fix the owner of the media volume, then runs the server as the unprivileged user `app`.
- The image holds no secret, no database file and no scan. `.dockerignore` keeps `data/`, `updates/`, the media folder and every SQLite file out.
- Scans are never a static route. `/media/scans/<scan id>/<slice>` is a view that needs a login. A radiologist gets a slice only while the scan is on their worklist. An admin may open any slice.

## Steps for the owner

1. **Project.** In Railway, create a project with an empty app service. Railway finds the `Dockerfile` at the root. Anyone with access to the workspace can open the service's shell and database, so use a workspace only the study team can reach. The first deploy was uploaded with `railway up` from a clean clone of main, with no GitHub connection. To redeploy, upload again the same way, or connect the repo in Railway.
2. **Database.** Add a Postgres database to the project.
3. **Volume.** Add a volume to the app service and mount it at `/data`. It holds the scan images and nothing else.
4. **Variables** on the app service (never in git):

   | Variable | Value |
   |---|---|
   | `DJANGO_SECRET_KEY` | A new random value of at least 50 characters. Do not reuse one from another environment |
   | `DJANGO_ALLOWED_HOSTS` | `seen-said.hsnb.site,healthcheck.railway.app` |
   | `DATABASE_URL` | A reference to the Postgres service's `DATABASE_URL` |
   | `MEDIA_ROOT` | `/data/media` |

   `DJANGO_SETTINGS_MODULE` is already `config.settings.prod` in the image. The app refuses to start if one of the four is missing, and refuses a `DATABASE_URL` that is not Postgres.
5. **Service settings.** Pre-deploy command: `python manage.py migrate --noinput`. Health check path: `/healthz/`, timeout 120 seconds. Railway finds the `Dockerfile` at the root by itself. The `railway.toml` file is deprecated by Railway, so these are service settings, not a file in git. Set them in the dashboard under the service's Settings. `railway environment edit` did not apply them when tried (CLI 5.62), so the first deploy set them through Railway's API (`serviceInstanceUpdate`).
6. **Domain.** In the app service, add the custom domain `seen-said.hsnb.site`. Railway shows a CNAME target (and sometimes a TXT record). Add them at the DNS host of `hsnb.site`. HTTPS is issued by Railway after the record resolves. Do not add the record for any other name.
7. **First accounts.** Open a shell on the service and run, once per person (the password is asked at a prompt, never typed in the command):

   ```sh
   python manage.py create_study_user <username> --role admin
   python manage.py create_study_user <username> --role radiologist
   ```

   There is no sign-up page. Accounts exist only because the owner created them.
8. **Check it.** `https://seen-said.hsnb.site/healthz/` answers `ok`. The login page loads. Signed out, `/api/reader/next/` answers 403 and a scan address answers 401 or 403.

## Demo data

`make seed` fills a local database with synthetic scans and test accounts. It is for development. Do not run it on the hosted database, because it creates accounts with a known password.

## Before real data

These are the owner's and the supervisor's decisions. They are not made in the repo.

- **Where the data may live.** Scans and reads are research data from patients. Check the dataset licences and Saudi data protection rules (PDPL, SDAIA, the ethics approval) for storing them on a host outside the Kingdom, or choose a host in it.
- **Backups.** Turn on Postgres backups and a copy of the volume, and decide who can restore them.
- **Access.** Limit who can open the host's dashboard and shell. They can read everything.
- **HSTS.** `prod.py` sets HSTS for one year on the host name only. Do not add `includeSubDomains` or preload while other subdomains of `hsnb.site` exist.

## Checks before a release

```sh
cd backend
DJANGO_SETTINGS_MODULE=config.settings.prod DJANGO_SECRET_KEY=<a throwaway value> DJANGO_ALLOWED_HOSTS=seen-said.hsnb.site \
  DATABASE_URL=postgresql://u:p@localhost/x MEDIA_ROOT=/tmp/media uv run python manage.py check --deploy
```

It reports two warnings on purpose: HSTS subdomains and preload (see above). Anything else is a problem. Build the image with `docker build .` before the first deploy.
