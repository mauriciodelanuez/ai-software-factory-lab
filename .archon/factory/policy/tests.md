# Test policy: ai-software-factory-lab

This policy adds to the pack's default test policy. Where they differ, this file wins.

- **Every bug fix adds a regression test** that fails without the fix and passes with it.
- **Every acceptance criterion that describes behaviour is proved by a test.**
- **Each behaviour is tested once, at the lowest layer that can observe it.** A business rule
  (stock arithmetic, validation in the service, what is stored) is tested in `tests/unit/`.
  `tests/integration/` tests only what the HTTP layer adds: status codes, error messages, response
  bodies and headers, query parameter handling, and the wiring from an endpoint to the service. Do
  not repeat a service rule through HTTP when an integration test already proves that the endpoint
  maps the relevant error or result.
- **Before adding a test, check that no existing test already guards the same break.** A new test
  must fail for at least one plausible defect that every existing test lets through.
- **Existing tests are never removed, skipped, marked `xfail` or weakened** to make a change pass.
  When an existing test contradicts the issue, stop and ask the operator instead.
- **Tests use the in-memory database fixtures** in `tests/conftest.py`. A test never writes to the
  default on-disk database or outside a temporary directory.
- **Coverage does not go down.** A change keeps or raises the total branch coverage reported by
  `uv run pytest --cov=app --cov-branch`.
- **Required checks before a change is proposed**, with their real output reported:
  `uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest`.
