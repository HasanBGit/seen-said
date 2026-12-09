# Contributing

Thanks for helping. The most useful contributions right now:

- **Radiologist feedback** on the findings list, the reading screens and the reviewer guide.
- Pointers to related work we missed (open an issue with the link).
- Bug reports and fixes for the platform and the analysis code.

## Ground rules

- Open an issue before large changes.
- Keep pull requests small and focused. Add or update tests.
- Any number we report must come from code in `backend/apps/analysis/`. Do not paste numbers by hand.
- Never commit scans, report text, radiologist reads, keys or `.env` files. See `.gitignore`.
- Do not add real patient data anywhere. Test data is synthetic.
- Respect module borders. `make check` runs the import rules, and a pull request that breaks them fails.

## Development

```bash
make setup
make check
```

`make check` runs `ruff check .`, `mypy`, `pytest`, `lint-imports`, ESLint, Vitest and the frontend build.

By contributing you agree that your code is licensed under the MIT License (`LICENSE`). See also the [code of conduct](CODE_OF_CONDUCT.md).
