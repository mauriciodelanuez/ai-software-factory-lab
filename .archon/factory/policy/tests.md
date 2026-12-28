# Test policy: ai-software-factory-lab

This policy adds to the pack's default test policy. Where they differ, this file wins.

- **Every bug fix adds a regression test** that fails without the fix and passes with it.
- **Every acceptance criterion that describes behaviour is proved by a test.** Service logic is
  tested in `tests/unit/`; HTTP behaviour (status codes, response bodies, headers) in
  `tests/integration/`.
- **Existing tests are never removed, skipped, marked `xfail` or weakened** to make a change pass.
  When an existing test contradicts the issue, stop and ask the operator instead.
- **Tests use the in-memory database fixtures** in `tests/conftest.py`. A test never writes to the
  default on-disk database or outside a temporary directory.
- **Coverage does not go down.** A change keeps or raises the total branch coverage reported by
  `uv run pytest --cov=app --cov-branch`.
- **Required checks before a change is proposed**, with their real output reported:
  `uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest`.
