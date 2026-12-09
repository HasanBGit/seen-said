.PHONY: setup dev seed check drift types

setup:
	cd backend && uv sync --locked
	cd frontend && npm ci --ignore-scripts
	cd backend && uv run python manage.py migrate

# Synthetic users, scans and report labels. Development only.
seed:
	cd backend && uv run python manage.py seed_demo

dev:
	@trap 'kill 0' INT TERM EXIT; \
	(cd backend && uv run python manage.py runserver 127.0.0.1:8000) & \
	(cd frontend && npm run dev -- --host 127.0.0.1) & \
	wait

types:
	cd backend && uv run python manage.py spectacular --file openapi.json
	cd frontend && npm run types

# Regenerates the token CSS, the OpenAPI file and the TypeScript types, and fails if they changed.
drift:
	@set -e; t=$$(mktemp -d); \
	cp frontend/src/styles/tokens.css $$t/tokens.css; \
	cp backend/openapi.json $$t/openapi.json; \
	cp frontend/src/lib/api-types.ts $$t/api-types.ts; \
	python3 tools/branding/build_tokens.py > /dev/null; \
	(cd backend && uv run python manage.py spectacular --file openapi.json > /dev/null); \
	(cd frontend && npm run -s types > /dev/null); \
	cmp -s frontend/src/styles/tokens.css $$t/tokens.css \
	  && cmp -s backend/openapi.json $$t/openapi.json \
	  && cmp -s frontend/src/lib/api-types.ts $$t/api-types.ts \
	  || { echo "Generated files were stale and are now regenerated. Review and commit them."; exit 1; }

check:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy apps config && uv run lint-imports && uv run pytest -q
	cd frontend && npm run lint && npm test && npm run build
	python3 tools/branding/check_contrast.py
	$(MAKE) drift
	@! grep -rIn "$$(printf '\342\200\224')" --exclude-dir=node_modules --exclude-dir=.venv --exclude-dir=.git --exclude-dir=dist --exclude-dir=media --exclude=uv.lock --exclude=package-lock.json . \
	  || { echo "Em dash found. Use a period, comma, colon or parentheses."; exit 1; }
