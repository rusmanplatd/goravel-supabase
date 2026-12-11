## Summary

<!-- Briefly describe what changed and why. -->

## Related Issue

<!-- e.g. Closes #123 -->

## Checklist

- [ ] `go vet ./...` and `go test -race ./...` pass (including `sdk-compliance.yaml` checks)
- [ ] Core SDK packages (`client`, `auth`, `postgrest`, `storage`, `realtime`, `functions`) remain pure-Go with zero `github.com/goravel/framework` imports
- [ ] Tests and `docs/` / `README.md` updated where applicable
