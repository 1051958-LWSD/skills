---
name: grade
description: Review a project and report a letter grade. Use when asked to review an entire project or compare several projects.
---

Assume the project is meant to be complete and ready to ship. Review and verify the full code-base and look for mistakes and performance regressions as you go. Use subagents to parallelize if possible. Report a letter grade and points to address in the following format. For example:

***

**Kestrel is currently an A-.** I verified with Python 3.13 and Go 1.24 matching the CI, and then probed suspicious spots myself. All the checks passed:
| | Check | Result |
| --: | --- | --- |
| 🟢 | `go vet` and `go test ./...` | Clean |
| 🟢 | End-to-end CLI smoke tests | Works |
| 🟢 | `ruff` and `mypy` | Clean |
| 🟢 | Worker pool tests | 12 of 12 |
| 🟢 | Queue tests | 28 of 28 |
| 🟢 | Docker build | Works |

Specific problems I found:
1. **Auth tokens are logged in plaintext on 401s.** The middleware formats the full `Authorization` header into structured error logs, exposing bearer tokens in stdout.
2. **The scheduler rebuilds the priority heap on every tick.** This contradicts the architecture notes. Under load, `reheap()` runs O(n log n) inside the mutex and stalls heartbeats.
3. **SSE streams never close on client disconnect.** A cancelled request context leaves the goroutine open, and idle connections accumulate until ulimit is hit.
4. **Retry backoff ignores `Retry-After` headers.** Clients get hammered with immediate retries during rate limits, and `jitterMs` is clamped to `0`.
5. **SQLite queries interpolate table names.** `fmt.Sprintf("SELECT * FROM %s", table)` accepts untrusted identifiers, bypassing parameterized bindings.

…and some weak spots:
* `ui/timeline.tsx`, `ui/diff.tsx` and `ui/inspector.tsx` are never loaded by any test (~850 lines, the frontend inspection panel). `worker/lease.go` has ~35% line coverage and `dlq.go` ~20% branch coverage.
* `deploy` uses `docker compose up --build` with no healthcheck or rollback, only `/healthz` is exposed, and TLS termination skips OCSP stapling.

Finally, smaller mistakes:
* `make release` breaks `make test`: `go test -mod=readonly` failed after a generated schema file was left untracked.
* CI uses `pip install` rather than `pip-sync`, runs `pytest` without `--parallel`, and uses unpinned `@main` actions.
* The watcher's `poll()` swallows every error with `err = nil`, so a corrupt manifest silently drops jobs.
* The repo ships no `CODEOWNERS` file.
