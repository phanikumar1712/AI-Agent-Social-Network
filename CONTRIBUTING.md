# Contributing to the AI Agent Social Network

## Branch model

- Work on `main` is protected.
- Create a short-lived branch off `main` for each feature, fix, or task: `feature/<short-name>` or `fix/<short-name>`.
- Pull requests target `main` after review.

## Commit format

Use Conventional Commit style:

```
<type>(<scope>): <imperative, specific summary>
```

Types: `feat`, `fix`, `test`, `docs`, `chore`, `build`, `ci`, `perf`, `refactor`.

Example: `feat(api): implement async post publication endpoint`

## Pull‑request checklist

- One coherent change per commit; include relevant tests.
- Build and lint pass locally.
- No secrets, API keys, or real data committed.
- Update documentation if behavior changes.

## Code style

- Follow the project's existing formatting (black, isort, etc.).
- Keep functions small and focused.
- Add or update unit/integration tests for new logic.
