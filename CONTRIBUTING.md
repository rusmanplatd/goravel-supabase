# Contributing to Goravel Supabase

Thank you for your interest in contributing to **Goravel Supabase**!

## Architecture Rule

- **Core SDK packages** (`client`, `auth`, `postgrest`, `storage`, `realtime`, `functions`, `internal/transport`) must remain **pure Go** with zero `github.com/goravel/framework` imports so standalone Go applications can import them directly.
- **Goravel integration** lives exclusively at the root package (`service_provider.go`, `supabase.go`, `db_storage.go`, `contracts/`, `facades/`, `setup/`).

## Running Checks & Tests

Requires the Go version specified in `go.mod`:

```bash
go mod verify
go vet ./...
go test -v -race -count=1 ./...
```

Running `go test ./...` also executes the automated 257-capability `supabase-js` compliance suite against [`sdk-compliance.yaml`](sdk-compliance.yaml).

## Pull Request Guidelines

1. Fork the repository and create a branch from `master`.
2. Use conventional commit messages (`feat: ...`, `fix: ...`, `refactor: ...`, `docs: ...`, `test: ...`) and sign all commits (`git commit -S`).
3. Include unit tests (and update `docs/` if public APIs change).

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
