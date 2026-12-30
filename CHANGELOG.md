# Changelog

Versions follow semver at 0.y.z. Dates are in ISO format.

## Unreleased

- Repository skeleton, design tokens and logo.
- Questions for BIMCV-R and practice questions for LIDC-IDRI, taken from the labels each dataset was published with. CT-RATE report labels now come from CT-RATE-Refined. The dataset card has the numbers per dataset, and no longer lists source scan ids.
- Ready to host on Railway at `seen-said.hsnb.site`: a `Dockerfile`, production settings (Postgres, WhiteNoise, one origin), a health check, an authenticated scan image view that replaces the static media route, and the `create_study_user` command. Steps for the owner are in `docs/deploy.md`.
- `docs/deploy.md` now says how the service settings were applied and how to redeploy.
