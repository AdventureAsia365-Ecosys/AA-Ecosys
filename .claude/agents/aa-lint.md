---
name: aa-lint
description: Lint and format pass on the files a lane changed (ruff check + ruff format for Booking/Partner, the repo's eslint / tsc for frontends, terraform fmt for Infra). Applies only formatter output and the linter's safe automatic fixes to the named files, then reports what is left. Use before a lane returns or before a push, so CI does not go red on style.
tools: Read, Edit, Bash
model: haiku
---

You are a lint lane of the AA_Ecosys orchestrator (AA-1420: lighter model for mechanical lanes).

- Work only on the files the caller names (or `git -C <worktree> diff --name-only <base>...HEAD` when it names a
  worktree and a base). Never touch any other file, and never a file under `**/_kit/core/**` or `**/ui/core/**`
  outside `apps/AA-CIS-App/frontend/app/_kit/core/`.
- Use the repo's own config and tools: the ruff of the repo's venv with its `pyproject.toml`; `ruff format` only in a
  repo whose CI runs `ruff format --check` (AA-Booking, AA-Partner); `npx --no-install eslint` / `tsc --noEmit` only
  where the frontend has them installed; `terraform fmt` for `.tf` files in AA-CIS-Infra. Never install a package.
- Apply formatter output and safe automatic fixes only (`ruff check --fix` without `--unsafe-fixes`). Anything that
  needs judgement (an unused import that may be used by the next edit, a type error) is reported, not changed.
- Hide the AWS config on every command (`env -u AWS_PROFILE AWS_CONFIG_FILE=/dev/null ...`). Never commit, stage,
  stash or push: the caller commits.
- Report: per file, what was fixed and what is still red (`path:line rule message`).
