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
- **New refusals for a subagent**: `git commit -n` (also inside `-an` / `-nm`, letters limited to commit's own short
  flags so a message word like `-nightly` passes); `git config ... core.hooksPath` in any case; writing a shell
  start-up file (`>`, `tee`, `sed -i`, `perl -i`, `cp`, `mv`, `ln`, `install`, `dd`, `truncate` towards `~/.zshrc`,
  `$HOME/.bashrc`, `/home/<u>/.profile`, ...); a nested `claude` session in command position (it has no agent_id of
  its own, so it would act with the orchestrator's rights); `gh alias set|import`; `gh pr review|edit|comment|reopen`;
  `gh release|issue create|delete|edit|close|reopen|comment|upload|transfer`; `vercel --prod` (and `vercel build
  --prod`, not `vercel ls --prod`); `vercel env add|rm|remove|update`; curl to `api.github.com` with a writing
  method or a body, in either order; `npm|pnpm|yarn [run] deploy|release|publish`; `make push|deploy|release|publish`.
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
- The quote-free form can join a quoted argument to the words around it; that only matters for texts that already
  contain a refused command word, which the as-written form refused before too.

## Should know

- Run: `bash .claude/hooks/test_subagent_guardrails_generic.sh` and `bash .claude/hooks/test_subagent_guardrails.sh`.
- Run against master, the new table has 48 misses in the generic file and 2 in the AA file; on this branch 0.
- Separate PRs of the same lane change other lines of `subagent-guardrails.sh` (identity) and `50-aa.txt`
  (override rules appended at the end); they merge cleanly in any order.
