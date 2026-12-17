# SeenSaid in one image: the React app is built first, then Django serves the API, the admin and that app.
# Base images are pinned by digest. Move a digest on purpose, after reading what changed (skill supply-chain).

FROM node:22-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS python-packages
COPY --from=ghcr.io/astral-sh/uv:0.11.11@sha256:798712e57f879c5393777cbda2bb309b29fcdeb0532129d4b1c3125c5385975a /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PATH=/opt/venv/bin:$PATH \
    DJANGO_SETTINGS_MODULE=config.settings.prod \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
RUN useradd --system --uid 10001 --no-create-home app
COPY docker-entrypoint.sh /docker-entrypoint.sh
WORKDIR /app
COPY --from=python-packages /opt/venv /opt/venv
COPY backend/ backend/
COPY catalogue/ catalogue/
COPY --from=frontend /app/frontend/dist frontend/dist
# The values on this line exist only for this one command. Nothing secret is built into the image.
RUN cd backend \
    && DJANGO_SECRET_KEY=build-only DJANGO_ALLOWED_HOSTS=build DATABASE_URL=postgresql://build@localhost/build MEDIA_ROOT=/tmp/build-media \
       python manage.py collectstatic --noinput \
    && test -f /app/frontend/dist/index.html
WORKDIR /app/backend
EXPOSE 8000
# The entrypoint starts as root only to fix the owner of the media volume, then drops to the unprivileged user `app`.
ENTRYPOINT ["/docker-entrypoint.sh"]
# The host sets PORT. The proxy in front of the container terminates HTTPS.
CMD ["sh", "-c", "exec gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers 2 --no-control-socket --access-logfile -"]
