---
name: supply-chain
description: "Use before adding or updating a dependency (uv or npm), editing a GitHub Actions workflow or a Dockerfile, or when someone asks whether a package or action is safe."
---

# Supply chain

Everything this repository installs, downloads or runs in CI is code someone else can change. The rules follow the [OWASP Top 10 2025, A03 Software Supply Chain Failures](https://top10.owasp.org/2025/A03_2025-Software_Supply_Chain_Failures) and the [GitHub Actions hardening guide](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions).

A new dependency, a workflow change and a Dockerfile change are all "ask first" (`AGENTS.md`).

## Adding a dependency

Before `uv add` or `npm install`:

1. **Do you need it?** The standard library, Django, DRF or an existing dependency first. Each package brings its own tree: read what it adds (`uv tree`, `npm ls`).
2. **Is it the right package?** Copy the name from the project's own docs, never from memory or a search result. Look it up on pypi.org or npmjs.com: release history, maintainers, a repository link that matches, downloads. A name one letter away from a famous package is an attack, not a typo.
3. **Is it alive?** A recent release, an open maintainer, a licence you can use. An abandoned package gets no security fixes.
4. **Install only from the official registry.** No `git+https://` URL, no direct wheel or tarball link, no `curl ... | sh`, no second index.
5. **One dependency per pull request.** Say why it is needed and what it adds to the tree.

After adding: commit the manifest and the lockfile together (`backend/pyproject.toml` with `backend/uv.lock`, `frontend/package.json` with `frontend/package-lock.json`). Read the lockfile diff. It shows the package you asked for and its dependencies, nothing else.

## Updating

- Update on purpose: a security advisory, a feature you need, an end of support. Not because a version is new.
- Read the changelog, update one package, run `make check`, and run the audit before and after.
- **Cooldown.** Attacks usually go live in a new release that is pulled within days. `uv lock --exclude-newer "7 days"` resolves only versions at least a week old. Making it a project setting is the owner's decision.
- Install from the lockfile everywhere: `uv sync --locked` and `npm ci`. They fail when the lockfile and the manifest disagree, so nothing resolves new versions behind your back.
- Install scripts: prefer `npm ci --ignore-scripts`. A package that needs a script is a reason to ask first.

## Audit

```bash
cd backend && uv export --format requirements-txt --no-hashes --no-emit-project --quiet > /tmp/req.txt
uvx pip-audit --no-deps --disable-pip -r /tmp/req.txt
cd frontend && npm audit --omit=dev
```

It lists known vulnerabilities for the exact locked versions. An advisory is not always reachable from our code: read it, say which feature it needs, and do not close it with "not used" unless you checked. Put the result in the pull request.

## GitHub Actions

- **Pin every third-party action to a full commit SHA,** with the tag as a comment (`uses: actions/checkout@<40 hex> # v4`). A tag can be moved to malicious code. Take the SHA from the action's own repository, not a fork.
- **Never put `${{ ... }}` from a person into a `run:` line.** PR titles, bodies, branch names, issue text and manual inputs are text someone typed. Pass each through `env:` and use the quoted shell variable.
- **Token permissions.** Each workflow starts with `permissions: contents: read`. A job that needs more asks for exactly that.
- **Triggers.** `pull_request`, never `pull_request_target` or `workflow_run` with code from a branch.
- **Secrets.** Only a job that needs one gets it, as an `env:` on the step. Never echo one or upload one as an artifact. A secret that reaches a log is revoked and rotated.
- **Prefer `actions/*`** and the tools' own actions. Do not add an action that one shell command replaces.
- Workflows change only through a pull request that the owner reviews.

## If a Dockerfile is added

- Run as a non-root user. Install in a build stage, so nothing in the final image can build or install.
- Pin the base image by version and digest, and move the digest on purpose.
- No secrets in the image: not in `ARG`, `ENV`, a copied file or a layer.
- Never `privileged`. Bind published ports to `127.0.0.1` behind the proxy.

## Checklist

- [ ] The package name is checked on the registry and installed from it only
- [ ] The manifest and the lockfile change together, and the diff shows only what you meant
- [ ] `pip-audit` and `npm audit` run before and after, with the result in the pull request
- [ ] Any new or changed action is pinned to a SHA and gets no secret it does not need
- [ ] No `${{ inputs.* }}` or `${{ github.event.* }}` inside a `run:` line
- [ ] Nothing secret is built into an image, printed or uploaded
- [ ] The owner is told about a workflow, Dockerfile or dependency change
