# Contributing

## Branch Model

- `main` branch contains production-ready code only
- Feature branches are created from `main` and merged via pull requests
- Branch naming: `feature/<short-description>`, `bugfix/<issue>`, `docs/<topic>`

## Commit subjects

Use a short imperative sentence without a type or scope prefix. For example, `Persist routing decisions before acknowledging events`. Include verification and relevant limitations in the body.

## Small Commit Rule

- Each commit should represent one coherent change
- Include tests where practical
- Avoid mixing formatting, schema changes, and behavior changes in one commit

## Pull Request Checklist

- [ ] Commit has a clear, prefix-free subject
- [ ] Tests are included and passing
- [ ] No unrelated changes in the same commit
- [ ] Documentation is updated if needed
