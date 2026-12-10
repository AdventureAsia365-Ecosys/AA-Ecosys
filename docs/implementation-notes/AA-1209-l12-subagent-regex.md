# AA-1209 lane l12 PR-B — subagent Bash guard: normalised matching and new write forms (S310 M5, M6, M12, SG-9)

Session S310 (10/12/2026), lane l12-guard-medium, Claude Code. Report: `docs/audits/2026-12-10-S310-hooks-test/README.md`
sections 3 (M5, M6 quick wins, M12) and the low table (SG-9). Runner: `.tmp-session/S310/hooks-test/tmp/run_sub.py`.

## Decisions

- **Three forms of the command are matched** (`subagent-guardrails.sh`): as written; whitespace folded (tabs, `\v`,
  `\f`, line continuations `\<newline>` and runs of spaces become one space); and that form with quotes and
  backslashes dropped. The third form closes `git "push"`, `git pu''sh`, `aws ecs "execute-command"` and
  `ship_m''erge.py` without a per-pattern change. It adds no refusal for the orchestrator (the hook still exits 0
  without an agent_id).
- **Option groups** (`00-generic.txt`): git takes `-C<dir>` without a space and the value options `--git-dir`,
  `--work-tree`, `--namespace`, ... with a space-separated value (a list, not any `--x value`, so `git --no-pager
  stash push` is not read as a push); aws takes `--opt=value`; `terraform -chdir <dir>` and `tofu` count.
- **gh api**: `-X=PUT`, a lower-case method (`-X put`) and a field without a space (`-fquery=...`) are writes.
- **New refusals for a subagent**: `git config ... core.hooksPath` writes in any case; writing a shell
  start-up file (`>`, `tee`, `sed -i`, `perl -i`, `cp`, `mv`, `ln`, `install`, `dd`, `truncate` towards `~/.zshrc`,
  `$HOME/.bashrc`, `/home/<u>/.profile`, ...); a nested `claude` session in command position (it has no agent_id of
  its own, so it would act with the orchestrator's rights); `gh alias set|import`; `gh pr review|edit|comment|reopen`;
  `gh release|issue create|delete|edit|close|reopen|comment|upload|transfer`; `vercel --prod` (and `vercel build
  --prod`, not `vercel ls --prod`); `vercel env add|rm|remove|update`; curl to `api.github.com` with a writing
  method or a body, in either order; `npm|pnpm|yarn [run] deploy|release|publish`; `make push|deploy|release|publish`.
- **Review fixes (lane l12b, independent adversarial review of S310), each with a test that failed before:**
  - B1: the `git commit -n` rule is dropped. It matched ` -n` inside a message (`git commit -m "chore: tidy -n flag
    docs"` was refused), every kit repo runs only a pre-push hook (which `-n` does not skip), and no regex over the
    raw text tells a message word from the option.
  - B2: the nested `claude` rule no longer has a bare `-c +` start, which fired on `grep -c claude ~/.claude.json`;
    the shell form is `(ba|z|da)?sh -<flags>c` (bash -c, sh -lc).
  - B3: `core.hooksPath` is refused only for a write (a value after the key), an `--unset`/`unset`, a
    `--remove-section`/`--rename-section core`, `git config --edit`, or `git -c core.hooksPath=`. grep -E has no
    lookahead, so the words between `config` and the key are a word class that excludes `--get*`, `--list`, `-l`
    and `get`: `git config --get core.hooksPath`, `git config get core.hooksPath` and `git config core.hooksPath`
    (no value) pass.
  - B4: `git -c alias.<x>=`, `git config alias.<x> <value>`, `git send-pack` / `git http-push` (and `git-send-pack`),
    `vercel <dir> --prod` (a path-like folder word), `vercel ... --target production`, curl short option groups
    (`-sX PUT`, `-XPOST`, `-sd`) and the host in any case (`API.GITHUB.COM`), and `xargs`, `time`, `setsid`, `nice`
    before a nested `claude`.
  - Also from the reviewer's table: the start-up file rule takes any path ending in the file name (`~user/.zshrc`,
    `/home/u//.zshrc`, `cd ~ && echo x >> .zshrc`, `>.bashrc`) and git config files (`~/.gitconfig`,
    `.git/config`), so `printf '[core]\n\thooksPath = ...' >> .git/config` is refused.
  - Second review round: every git rule added for B3/B4 (`core.hooksPath` writes and `-c`, `alias.` through `-c` and
    `config`, `send-pack` / `http-push`) now uses the same global-option group as the push rule, with the
    `--git-dir|--work-tree|--namespace|... <value>` alternative; before, `git --work-tree . -c alias.p=push p`,
    `git --namespace x -c alias.p=push p` and `git --work-tree . send-pack ...` passed. Seven new `t 2` cases. The
    rc-file case uses `~u/.zshrc`: the kit sources stay generic (`tools/project-kit/check_kit_sources.py` refuses
    personal names in `.claude/hooks/**`).
- **`python3 -m tools.github.ship_merge`**: the AA rule takes a dotted module path (`50-aa.txt`).
- Not done here (the report leaves them to the tech lead): variables and `$(...)` as the program, `xargs git`,
  `python3 -c` with an argv list, `sh ./x.sh` without reading the file, `gh <alias>`. No regex can close those; the
  credential-side design (no write token in a subagent's shell, or a pre-push marker only the orchestrator has) is
  the open decision.

## Changed

- `.claude/hooks/subagent-guardrails.sh` (kit source): the two normalised forms and the three-line grep.
- `.claude/hooks/subagent-guardrails.d/00-generic.txt` (kit source, generic names only): option groups and the new
  rules above. `.claude/hooks/subagent-guardrails.d/50-aa.txt`: dotted `-m` module path.
- Tests: `test_subagent_guardrails_generic.sh` (every repro of M5, the M6 quick wins, M12, SG-9, plus near misses
  and main-session checks); `test_subagent_guardrails.sh` (`-m tools.github.ship_merge`).

## Tradeoffs

- A subagent's `cp ~/.zshrc /tmp/x` is refused (the rc-file rule does not tell a source from a target). Reading
  with `cat` or `grep` stays open.
- A subagent's `git -c core.hooksPath=<x> <read command>` is refused too; `git config core.hooksPath 2>/dev/null`
  reads `2>/dev/null` as a value and is refused (write the read as `git config --get core.hooksPath`).
- The quote-free form can join a quoted argument to the words around it; that only matters for texts that already
  contain a refused command word, which the as-written form refused before too.

## Should know

- Run: `bash .claude/hooks/test_subagent_guardrails_generic.sh` and `bash .claude/hooks/test_subagent_guardrails.sh`.
- Run against master, the new table has 48 misses in the generic file and 2 in the AA file; on this branch 0.
- Merge order of the three S310 hook PRs: override scope (A), then this PR (B), then the shell guard PR (C, built on
  A and B). This PR is cut from master on its own: it changes other lines of `subagent-guardrails.sh` and `50-aa.txt`
  than A, so it merges cleanly after A.
- The hook runs one grep per pattern and form; the generic table takes about a minute (183 cases), the AA table
  about 50 s on the dev machine.
