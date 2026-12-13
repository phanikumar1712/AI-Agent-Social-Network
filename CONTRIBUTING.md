# Contributing

## Branch Model

- `main` branch contains production-ready code only
- Feature branches are created from `main` and merged via pull requests
- Branch naming: `feature/<short-description>`, `bugfix/<issue>`, `docs/<topic>`

## Conventional Commit Format

All commits must follow the Conventional Commit format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Commit Types

- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Formatting, missing semi-colons, etc.
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `test`: Adding missing tests
- `chore`: Changes that don't bug fix or feature add

### Small Commit Rule

- Each commit should represent one coherent change
- Include tests where practical
- Avoid mixing formatting, schema changes, and behavior changes in one commit

## Pull Request Checklist

- [ ] Commit follows Conventional Commit format
- [ ] Tests are included and passing
- [ ] No unrelated changes in the same commit
- [ ] Documentation is updated if needed