# Land policy: ai-software-factory-lab

This repository is a laboratory used to evaluate the factory. `land_gate` is not set, so it is
`shadow`: an operator decides every merge, and the land gate only reports what this policy would
have done. The policy is written as if the gate acted on it, so its judgments can be compared with
the operator's before automatic landing is ever enabled.

## A ready change may land without an ask only when all of these hold

- The required CI check `lint-and-test` is green at the change's head.
- The pull request closes exactly one issue with a closing keyword (`Closes #N`).
- That issue carries `type:bug`, `type:tests` or `type:docs`, and `complexity:S`, and carries
  neither `risk:high` nor `blocked`.
- The diff touches only files under `app/`, `tests/` or `docs/`, or `README.md`.
- The diff adds and removes at most 300 lines in total.
- No existing test is removed, skipped, marked `xfail` or has its assertions weakened.

## Always ask the operator

Whatever the rules above say, a change is never landed without an operator when it:

- Touches a protected path: `.github/`, `.archon/`, `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`
  or `uv.lock`.
- Changes authentication, authorisation, security or the handling of secrets, or its issue
  carries `risk:high`.
- Adds or upgrades a dependency.
- Adds a database table or changes the schema of an existing one.
- Does not demonstrate every acceptance criterion of its issue, or the issue is ambiguous.

## How a change is merged

- As one squashed commit, keeping the closing keyword so GitHub closes the linked issue only when
  the change is merged into `main`.
- The branch is not deleted.

## After a change has landed

- The `lint-and-test` check must be green on `main` at the merge commit. When it is red, leave an
  ask for the operator. Never push a fix directly to `main`: it is protected.
