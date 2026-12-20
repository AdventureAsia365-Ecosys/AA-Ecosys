#!/usr/bin/env bash
# Pre-push checks for the AA-Ecosys root repo (AA-993 H1, ADR draft D5).
#
# Runs the same commands as this repo's CI before a push, so a red CI run is caught locally:
#   - .github/workflows/docs-lint.yml : lint-tool unit tests, front-matter, PRD refs, ADR index, single-line AWS CLI,
#     alarm runbook links, literal resource IDs (warn-only), generated docs blocks and the doc map (AA-1132), the
#     backtick names (Terraform addresses fail, the rest warn) and the new audit images gate (AA-1132 A7, A9), plus the
#     docs impact of the change (warn only, AA-1132 A6), the required doc pages of a route-control change, the retired
#     phrases of the docs pages and the repos named in docs/llms.txt (AA-1282), the spec tools tests and the resource-ID check of
#     .kiro/specs as an error (AA-1137), weekday names next to dates on the added lines (AA-1425),
#     markdownlint-cli2 0.23.2, lychee offline links; the lessons log Guard field (tools/docs/check_lessons.py --base,
#     AA-1449) when skill/aa-lessons/lessons.md changes (local runs only: --ci leaves it to its own docs-lint step);
#   - .github/workflows/contracts.yml : contract/ADR unit tests, check_contracts.py, check_adr_numbers.py;
#   - .github/workflows/ops-drills.yml : GRD-25 (S316 root #1364: a runbook's last_tested changed and the generated
#     drill table of docs/ops/README.md went stale) the drill table unit tests and tools/ops/drill_table.py check, when
#     a runbook page, the drill registry or the tool changes (`render --write` fixes a stale table);
#   - .github/workflows/lean-guard.yml : AA-1161 tools/repo/lean_guard.py on the pushed commits (always, local runs;
#     refuses an image > 500 KiB, > 10 MiB of images, dist/*.zip, executables, files > 5 MiB not in .lean-allow, a literal
#     provider key and, locally, a push while a rebase is in progress), and
#     its unit tests when tools/repo/ changes; tools/repo/gitleaksignore_guard.py (S290: no pinned fingerprint of
#     .gitleaksignore dropped, a history rewrite adds pins) when .gitleaksignore or tools/repo/ changes;
#   - .github/workflows/secret-scan.yml: gitleaks on the pushed commits, only when a working gitleaks is found
#     (local convenience; CI keeps its own pull_request_target job, so --ci never runs it). The binary comes from
#     tools/github/gitleaks_resolve.py (S281): AA_GITLEAKS, then .tmp-session/gitleaks-8301/gitleaks of this checkout
#     or of the clone's main checkout, then PATH; a candidate whose `gitleaks version` fails (a mise shim with no
#     version set) is passed over for the next one. No working gitleaks (or a resolver that crashes) fails the push,
#     naming the candidates it passed over; AA_SKIP_GITLEAKS=1 skips the scan with a warning (same rule as the PR
#     opener in tools/github), so a deliberate skip never looks like an accidental one.
# Every command below is copied from those workflow files. When a workflow step changes, change it here too.
#
# Modes:
#   (default)  fast: only the workflows whose path filter matches `git diff --name-only <base>...HEAD`
#              (base: origin/master, or $AA_PREPUSH_BASE). A selected workflow runs all its checks, unit tests
#              included (they read live repo content such as docs/contracts and docs/adr); markdownlint runs on the
#              changed docs/**/*.md files only. Missing optional binaries (lychee, npx) are skipped with the
#              install step: CI still runs them. gitleaks is not optional: no working binary fails the push unless
#              AA_SKIP_GITLEAKS=1. If the diff cannot be computed, every check runs.
#   --full     every check on the whole repo, as CI runs it (also: AA_PREPUSH=full).
#   --ci       reserved for H2 (CI calls `scripts/pre-push.sh --full --ci`): never skips by diff, a missing tool or a
#              tool version other than CI's is a failure, no gitleaks (CI has its own job), ADR numbers use $BASE_SHA.
#   --hook     set by .githooks/pre-push: reads git's pre-push lines from stdin (deleted refs are skipped).
#   --self-test runs the selection, failure and hook-input logic on fixtures; no lint tool is invoked.
#   --plan     print the checks fast mode would run for the current diff, run nothing.
#
# Install: scripts/install-hooks.sh. Bypass one push: git push --no-verify. Remove: git config --unset core.hooksPath.
set -euo pipefail
# S272: never inherit git's repo-local variables (GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, ...). A hook gets them from
# git; a test below that runs git in a temporary repo would then act on this repo. The repo is found from the
# working directory instead (.githooks/pre-push cds to the top level first).
unset $(git rev-parse --local-env-vars)

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="$SELF_DIR/$(basename "${BASH_SOURCE[0]}")"
MODE=fast
CI_MODE=0
HOOK=0
PLAN_ONLY=0
SELF_TEST=0
[ "${AA_PREPUSH:-}" = "full" ] && MODE=full
while [ $# -gt 0 ]; do
  case "$1" in
    --full) MODE=full ;;
    --ci) CI_MODE=1; MODE=full ;;
    --hook) HOOK=1 ;;
    --plan) PLAN_ONLY=1 ;;
    --self-test) SELF_TEST=1 ;;
    -h|--help) sed -n '2,25p' "$0"; exit 0 ;;
    *) # git passes <remote name> <remote url> to the hook
      [ "$HOOK" = 1 ] || { echo "pre-push: unknown option $1 (see --help)" >&2; exit 2; } ;;
  esac
  shift
done

MDL_VERSION=0.23.2      # docs-lint.yml: markdownlint-cli2-action v24.2.0 pins markdownlint-cli2 0.23.2
LYCHEE_VERSION=0.24.2   # docs-lint.yml: .github/actions/lychee/pins.txt pins lychee v0.24.2 (S273)
GITLEAKS_VERSION=8.30.1 # secret-scan.yml: GITLEAKS_IMAGE

# --- check selection (pure: file list on stdin -> check ids on stdout) -------------------------------------------
# Path filters copied from the workflows' `on.pull_request.paths`. In a bash `case` pattern `*` also matches `/`,
# so `docs/*` is `docs/**` and `.claude/*.md` is `.claude/**/*.md`.
is_docs_lint_path() {
  case "$1" in
    docs/*|skill/*|.kiro/steering/*|.kiro/specs/*|.claude/*.md|tools/docs/*|tools/spec/*|tools/llm/*route*|.markdownlint-cli2.jsonc|.github/workflows/docs-lint.yml) return 0 ;;
  esac
  return 1
}
is_lean_path() {
  case "$1" in
    tools/repo/*|.github/workflows/lean-guard.yml) return 0 ;;
  esac
  return 1
}
is_ops_drills_path() {
  case "$1" in
    docs/ops/runbooks/*|docs/ops/drills/*|docs/ops/README.md|docs/ops/incident-response.md|docs/ops/calendar.yaml|tools/ops/drill_table.py|tools/ops/test_drill_table.py|tools/ops/golive_gate.py|.github/workflows/ops-drills.yml) return 0 ;;
  esac
  return 1
}
is_contracts_path() {
  case "$1" in
    docs/contracts/*|docs/adr/*|tools/contracts/*|tools/adr/*|.github/workflows/contracts.yml) return 0 ;;
  esac
  return 1
}

# plan_checks <fast|full> <ci 0|1>: reads changed paths (one per line) on stdin, prints the check ids in run order.
# CI runs every step of a workflow once its path filter matches, so a selected workflow runs all its checks here too.
plan_checks() {
  local mode="$1" ci="$2" f docs=0 contracts=0 md=0 lean=0 baseline=0 lessons=0 ops=0
  if [ "$mode" = full ]; then
    docs=1; contracts=1; md=1; lean=1; baseline=1; lessons=1; ops=1
  else
    while IFS= read -r f; do
      [ -n "$f" ] || continue
      if is_docs_lint_path "$f"; then docs=1; fi
      if is_contracts_path "$f"; then contracts=1; fi
      if is_ops_drills_path "$f"; then ops=1; fi
      if is_lean_path "$f"; then lean=1; baseline=1; fi
      if [ "$f" = .gitleaksignore ]; then baseline=1; fi
      if [ "$f" = skill/aa-lessons/lessons.md ]; then lessons=1; fi
      case "$f" in docs/*.md|.markdownlint-cli2.jsonc|.github/workflows/docs-lint.yml) md=1 ;; esac
    done
  fi
  if [ "$docs" = 1 ]; then
    echo docs-unit
    echo frontmatter; echo prd-refs; echo adr-index; echo aws-multiline; echo alarm-runbooks; echo resource-ids
    echo gen-sections; echo doc-map; echo doc-owners; echo required-docs; echo code-refs; echo audit-images; echo docs-impact
    echo retired-phrases; echo llms-repos; echo weekdays
    echo spec-unit; echo lane-unit; echo spec-ids
    if [ "$md" = 1 ]; then echo markdownlint; fi
    echo lychee
  fi
  if [ "$contracts" = 1 ]; then
    echo contracts-unit; echo adr-unit; echo contracts; echo adr-numbers
  fi
  if [ "$ops" = 1 ]; then echo ops-unit; echo ops-drills; fi
  if [ "$lean" = 1 ]; then echo lean-unit; fi
  if [ "$baseline" = 1 ]; then echo baseline-guard; fi
  if [ "$ci" != 1 ]; then
    # AA-1449: CI runs check_lessons in its own docs-lint step (Lessons log), so only a local push adds it here
    if [ "$lessons" = 1 ]; then echo lessons; fi
    echo lean-guard; echo gitleaks
  fi
}

# markdownlint targets in fast mode: changed docs/**/*.md that still exist (the config's ignores still apply);
# the whole glob when the config or the workflow changed.
md_targets() {
  local f all=0 out=()
  while IFS= read -r f; do
    case "$f" in .markdownlint-cli2.jsonc|.github/workflows/docs-lint.yml) all=1 ;; docs/*.md) if [ -f "$f" ]; then out+=("$f"); fi ;; esac
  done
  if [ "$all" = 1 ]; then echo 'docs/**/*.md'; else printf '%s\n' "${out[@]+"${out[@]}"}"; fi
}

# hook_has_refs: reads git's pre-push stdin (<local ref> <local sha> <remote ref> <remote sha>); returns 0 when at
# least one ref is pushed (not deleted), 1 when the push only deletes refs. Notes when a pushed sha is not HEAD.
hook_has_refs() {
  local head_sha lref lsha _rref _rsha any=1
  head_sha=$(git rev-parse HEAD)
  while read -r lref lsha _rref _rsha; do
    [ -n "${lsha:-}" ] || continue
    case "$lsha" in *[!0]*) ;; *) continue ;; esac # all zeros: a deleted ref, nothing to check
    any=0
    if [ "$lsha" != "$head_sha" ]; then
      echo "pre-push: note: pushing ${lref} (${lsha:0:12}), but the checks run on the checked-out tree (HEAD ${head_sha:0:12})."
    fi
  done
  return "$any"
}

# --- tool hints ----------------------------------------------------------------------------------------------------
install_hint() {
  case "$1" in
    lychee) echo "install lychee v$LYCHEE_VERSION (the CI binary, sha256-checked: python3 .github/scripts/lychee_bin.py fetch --dest /tmp/lychee-cache --bin ~/.local/bin)" ;;
    gitleaks) echo "install gitleaks v$GITLEAKS_VERSION (secret-scan.yml GITLEAKS_IMAGE) at .tmp-session/gitleaks-8301/gitleaks from https://github.com/gitleaks/gitleaks/releases (linux_x64 tar.gz, checked against the release checksums), or set AA_GITLEAKS" ;;
    npx) echo "install Node.js (it ships npx); markdownlint-cli2@$MDL_VERSION then runs through npx --yes" ;;
    *) echo "install '$1'" ;;
  esac
}
# ci_version <bin>: the version CI uses, empty when the script does not check it (npx: the package is pinned).
ci_version() {
  case "$1" in lychee) echo "$LYCHEE_VERSION" ;; gitleaks) echo "$GITLEAKS_VERSION" ;; esac
}
# local_version <bin>: the installed version number, empty when it cannot be read.
local_version() {
  local raw=""
  case "$1" in
    lychee) raw=$(lychee --version 2>/dev/null) || true ;;
    gitleaks) if [ -n "$GITLEAKS_EXE" ]; then raw=$("$GITLEAKS_EXE" version 2>/dev/null) || true; fi ;;
  esac
  { grep -oE '[0-9]+\.[0-9]+\.[0-9]+' <<<"$raw" | head -1; } || true
}
# bin_path <bin>: the executable a check runs, empty when there is none. gitleaks: resolve_gitleaks sets it.
bin_path() {
  case "$1" in
    gitleaks) echo "$GITLEAKS_EXE" ;;
    *) command -v "$1" 2>/dev/null || true ;;
  esac
}
# resolve_gitleaks <workspace root>...: sets GITLEAKS_EXE (empty: none works), GITLEAKS_NOTE (candidates passed over)
# and GITLEAKS_CRASH (the resolver failed without its "no working gitleaks" answer: a crash, never read as "none").
# S281: `command -v gitleaks` found a mise shim with no version set; the check then failed and blocked the push.
GITLEAKS_EXE=""
GITLEAKS_NOTE=""
GITLEAKS_CRASH=""
resolve_gitleaks() {
  local args=() r err rc=0
  for r in "$@"; do args+=(--root "$r"); done
  err=$(mktemp)
  GITLEAKS_EXE=$("$PY" -B "$SELF_DIR/../tools/github/gitleaks_resolve.py" "${args[@]}" 2>"$err") || rc=$?
  GITLEAKS_NOTE=$(grep -m1 '^gitleaks candidates skipped:' "$err" | sed 's/^gitleaks candidates skipped: //' || true)
  GITLEAKS_CRASH=""
  if [ "$rc" != 0 ]; then
    GITLEAKS_EXE=""
    if ! grep -q '^no working gitleaks' "$err"; then
      GITLEAKS_CRASH="gitleaks_resolve.py exit $rc: $({ grep -v '^[[:space:]]*$' "$err" || true; } | tail -1 | cut -c1-200)"
    fi
  elif [ -z "$GITLEAKS_EXE" ]; then
    GITLEAKS_CRASH="gitleaks_resolve.py exit 0 but printed no path"
  fi
  rm -f "$err"
}

# --- running and reporting -----------------------------------------------------------------------------------------
PY_DEPS_OK=1
PY=python3
declare -a FAILED=() SKIPPED=() WARNED=()
TOTAL_START=$(date +%s%N)

# run_check <id> <workflow step> <needs: py-deps|bin:<name>|-> <command...>
run_check() {
  local id="$1" step="$2" needs="$3"; shift 3
  local shown="$*" t0 t1 rc bin want have
  case "$needs" in
    py-deps)
      if [ "$PY_DEPS_OK" = 0 ]; then
        echo "FAIL $id: Python deps missing for $PY (jsonschema, referencing, PyYAML)."
        echo "     fix: scripts/install-hooks.sh   (or: $PY -m pip install -r tools/docs/requirements.txt -r tools/contracts/requirements.txt)"
        FAILED+=("$id|$step|$shown"); return 0
      fi ;;
    bin:*)
      bin="${needs#bin:}"
      if [ "$bin" = gitleaks ] && [ "$CI_MODE" != 1 ]; then
        # S281 review: a missing or unresolvable scanner fails the push; only an explicit AA_SKIP_GITLEAKS=1 skips it
        if [ "${AA_SKIP_GITLEAKS:-}" = 1 ]; then
          echo "skip $id: gitleaks skipped (AA_SKIP_GITLEAKS=1); CI's Secret Scan is the only scan"
          SKIPPED+=("$id"); return 0
        fi
        if [ -n "$GITLEAKS_CRASH" ]; then
          echo "FAIL $id: could not resolve gitleaks ($GITLEAKS_CRASH)"
          echo "     AA_SKIP_GITLEAKS=1 skips the scan (CI's Secret Scan still runs)"
          FAILED+=("$id|$step|$shown"); return 0
        fi
        if [ -z "$(bin_path "$bin")" ]; then
          echo "FAIL $id: no working gitleaks; $(install_hint "$bin")"
          if [ -n "$GITLEAKS_NOTE" ]; then echo "     passed over: $GITLEAKS_NOTE"; fi
          echo "     AA_SKIP_GITLEAKS=1 skips the scan (CI's Secret Scan still runs)"
          FAILED+=("$id|$step|$shown"); return 0
        fi
      fi
      if [ -z "$(bin_path "$bin")" ]; then
        if [ "$CI_MODE" = 1 ]; then echo "FAIL $id: '$bin' not installed; $(install_hint "$bin")"; FAILED+=("$id|$step|$shown")
        else
          echo "skip $id: no working '$bin' (CI still runs it: $step)"
          echo "     $(install_hint "$bin")"
          SKIPPED+=("$id")
        fi
        return 0
      fi
      want=$(ci_version "$bin")
      if [ -n "$want" ]; then
        have=$(local_version "$bin")
        if [ "$have" != "$want" ]; then
          if [ "$CI_MODE" = 1 ]; then
            echo "FAIL $id: $bin ${have:-(unknown version)} installed, CI uses $want; $(install_hint "$bin")"
            FAILED+=("$id|$step|$shown"); return 0
          fi
          echo "warn $id: $bin ${have:-(unknown version)} installed, CI uses $want (results may differ); $(install_hint "$bin")"
          WARNED+=("$id-version")
        fi
      fi ;;
  esac
  echo "---- $id ($step)"
  echo "     \$ $shown"
  t0=$(date +%s%N)
  rc=0; "$@" || rc=$?
  t1=$(date +%s%N)
  if [ "$rc" = 0 ]; then echo "ok   $id ($(( (t1 - t0) / 1000000 )) ms)"
  else echo "FAIL $id (exit $rc, $(( (t1 - t0) / 1000000 )) ms)"; FAILED+=("$id|$step|$shown"); fi
}

# summarize: prints the result; returns 0 when no check failed, 1 otherwise (never relies on errexit).
summarize() {
  local total_ms entry id step cmd
  total_ms=$(( ($(date +%s%N) - TOTAL_START) / 1000000 ))
  echo
  if [ "${#FAILED[@]}" = 0 ]; then
    if [ "${#SKIPPED[@]}" = 0 ]; then echo "pre-push: all checks passed in ${total_ms} ms."
    else echo "pre-push: passed with ${#SKIPPED[@]} skipped in ${total_ms} ms (CI still runs: ${SKIPPED[*]})."; fi
    return 0
  fi
  echo "pre-push: ${#FAILED[@]} check(s) failed in ${total_ms} ms. The push is blocked."
  for entry in "${FAILED[@]}"; do
    IFS='|' read -r id step cmd <<<"$entry"
    echo "  FAIL $id   [CI: $step]"
    echo "       command: $cmd"
  done
  echo "Fix and push again; the whole CI-equivalent run is: scripts/pre-push.sh --full"
  echo "To push anyway (CI will still run these checks): git push --no-verify"
  return 1
}

run_planned() {
  local id out
  local -a targets
  for id in $PLAN; do
    case "$id" in
      docs-unit) run_check "$id" "docs-lint.yml: Unit tests of the lint tools" py-deps "$PY" -m unittest discover -s tools/docs -p 'test_*.py' ;;
      frontmatter) run_check "$id" "docs-lint.yml: Front-matter schema" py-deps "$PY" tools/docs/check_frontmatter.py ;;
      prd-refs) run_check "$id" "docs-lint.yml: PRD references" py-deps "$PY" tools/docs/check_prd_refs.py ;;
      adr-index) run_check "$id" "docs-lint.yml: ADR status and index" - "$PY" tools/docs/check_adr_index.py docs/adr ;;
      aws-multiline) run_check "$id" "docs-lint.yml: Single-line AWS CLI" - "$PY" tools/docs/check_docs_text.py aws-multiline ;;
      alarm-runbooks) run_check "$id" "docs-lint.yml: Alarm runbook links" - "$PY" tools/docs/check_alarm_runbooks.py ;;
      gen-sections) run_check "$id" "docs-lint.yml: Generated docs blocks" py-deps "$PY" tools/docs/gen_sections.py --check ;;
      doc-map) run_check "$id" "docs-lint.yml: Doc map" py-deps "$PY" tools/docs/doc_impact.py validate ;;
      doc-owners) run_check "$id" "docs-lint.yml: Doc owners" py-deps "$PY" tools/docs/docs_freshness.py validate ;;
      required-docs)
        # AA-1282: a doc-map entry marked `required` (route control -> docs/architecture/ai-gateway.md) fails while open.
        if git rev-parse -q --verify "$BASE^{commit}" >/dev/null; then
          run_check "$id" "docs-lint.yml: Required doc pages (route control)" py-deps "$PY" tools/docs/doc_impact.py check --repo AA-Ecosys --base "$BASE" --required
        else echo "skip required-docs: base $BASE not found"; SKIPPED+=("$id"); fi ;;
      retired-phrases) run_check "$id" "docs-lint.yml: Retired phrases (docs pages)" - "$PY" tools/docs/check_docs_text.py retired-phrases --mode error --scope docs ;;
      weekdays)
        # AA-1425 (S313 lesson 71): a weekday written next to a date is that date's weekday, on the added lines only
        local wbase="$BASE"
        if [ "$CI_MODE" = 1 ] && [ -n "${BASE_SHA:-}" ]; then wbase="$BASE_SHA"; fi
        if git rev-parse -q --verify "$wbase^{commit}" >/dev/null; then
          run_check "$id" "docs-lint.yml: Weekday names match their dates" - "$PY" tools/docs/check_weekdays.py --base "$wbase"
        else echo "skip weekdays: base $wbase not found"; SKIPPED+=("$id"); fi ;;
      llms-repos) run_check "$id" "docs-lint.yml: Repos in llms.txt" - "$PY" tools/docs/check_docs_text.py llms-repos ;;
      code-refs) run_check "$id" "docs-lint.yml: Backtick names" py-deps "$PY" tools/docs/check_code_refs.py --summary --strict-rules tf-address ;;
      audit-images)
        local ibase="$BASE"
        if [ "$CI_MODE" = 1 ] && [ -n "${BASE_SHA:-}" ]; then ibase="$BASE_SHA"; fi
        if git rev-parse -q --verify "$ibase^{commit}" >/dev/null; then
          run_check "$id" "docs-lint.yml: New audit images" py-deps "$PY" tools/docs/check_images.py --new-audit-images --base "$ibase"
        else echo "skip audit-images: base $ibase not found"; SKIPPED+=("$id"); fi ;;
      docs-impact)
        # AA-1132 A6: warn only (never fails a push, as in every repo's Docs impact check): root code that pages
        # describe (docs/catalogue/doc-map.yaml). App repos run the same tool: python <root>/tools/docs/doc_impact.py
        # check --repo <Repo> --base origin/main.
        if git rev-parse -q --verify "$BASE^{commit}" >/dev/null; then
          out=$("$PY" tools/docs/doc_impact.py check --repo AA-Ecosys --base "$BASE" 2>&1) || true
          case "$out" in *OPEN*) echo "warn docs-impact (warn-only): pages to check for this change:"; printf '%s\n' "$out" | grep OPEN | sed 's/^/     /'; WARNED+=("$id") ;;
            *) echo "ok   docs-impact: $out" ;; esac
        else echo "skip docs-impact: base $BASE not found"; SKIPPED+=("$id"); fi ;;
      # AA-1137: the spec checker + lane.js tests, and no resource ID in a spec (error, specs ship in public repos)
      spec-unit) run_check "$id" "docs-lint.yml: Spec tools tests" - "$PY" -m unittest discover -s tools/spec -p 'test_*.py' ;;
      lane-unit) run_check "$id" "docs-lint.yml: Spec tools tests" bin:node node --test tools/workflows/test_lane.cjs ;;
      spec-ids) run_check "$id" "docs-lint.yml: Spec files carry no resource ID" - "$PY" tools/docs/check_docs_text.py resource-ids --mode error --scope .kiro/specs ;;
      resource-ids)
        # warn-only in CI too: print a one-line count, never fail
        out=$("$PY" tools/docs/check_docs_text.py resource-ids --mode warn 2>&1 | tail -1) || true
        echo "warn resource-ids (warn-only, as in CI): $out"; WARNED+=("$id") ;;
      markdownlint)
        targets=()
        if [ "$MODE" = full ]; then targets=('docs/**/*.md'); else mapfile -t targets < <(printf '%s\n' "$CHANGED" | md_targets); fi
        if [ "${#targets[@]}" = 0 ] || [ -z "${targets[0]}" ]; then echo "skip markdownlint: no changed docs page left"; SKIPPED+=("$id"); continue; fi
        run_check "$id" "docs-lint.yml: Markdown style" bin:npx npx --yes "markdownlint-cli2@$MDL_VERSION" "${targets[@]}" ;;
      lychee)
        run_check "$id" "docs-lint.yml: Internal links (offline)" bin:lychee lychee --config tools/docs/lychee.toml --exclude-path docs/linear-export 'docs/**/*.md' ;;
      lessons)
        # AA-1449 (S316): a lesson line without a valid Guard field turned the root CI red after the push; same
        # command as docs-lint.yml "Lessons log (Guard field)", against the push base instead of FETCH_HEAD.
        if git rev-parse -q --verify "$BASE^{commit}" >/dev/null; then
          run_check "$id" "docs-lint.yml: Lessons log (Guard field)" - "$PY" tools/docs/check_lessons.py --base "$BASE"
        else echo "skip lessons: base $BASE not found"; SKIPPED+=("$id"); fi ;;
      lean-unit) run_check "$id" "lean-guard.yml: Unit tests of the guard" - "$PY" -B -m unittest discover -s tools/repo -p 'test_*.py' ;;
      baseline-guard)
        # S290: a pinned .gitleaksignore fingerprint is never dropped (old commits stay on refs/pull/*/head).
        if [ "$CI_MODE" = 1 ] && [ -n "${BASE_SHA:-}" ]; then
          run_check "$id" "lean-guard.yml: gitleaks baseline guard" - "$PY" -B tools/repo/gitleaksignore_guard.py --base "$BASE_SHA"
        else
          run_check "$id" "lean-guard.yml: gitleaks baseline guard" - "$PY" -B tools/repo/gitleaksignore_guard.py --base "$BASE" --allow-missing-base
        fi ;;
      lean-guard)
        # AA-1161: what the push adds (base...HEAD); a missing base skips here with a note (CI checks every PR).
        run_check "$id" "lean-guard.yml: Lean repo guard" - "$PY" -B tools/repo/lean_guard.py --base "$BASE" --allow-missing-base ;;
      ops-unit) run_check "$id" "ops-drills.yml: Unit tests" - "$PY" -m unittest discover -s tools/ops -p 'test_drill_table.py' ;;
      ops-drills)
        run_check "$id" "ops-drills.yml: Drill tables and registry (fix a stale table: $PY tools/ops/drill_table.py render --write)" - "$PY" tools/ops/drill_table.py check ;;
      contracts-unit) run_check "$id" "contracts.yml: Unit tests of the checks" py-deps "$PY" -m unittest discover -s tools/contracts -p 'test_*.py' ;;
      adr-unit) run_check "$id" "contracts.yml: Unit tests of the checks" - "$PY" -m unittest discover -s tools/adr -p 'test_*.py' ;;
      contracts) run_check "$id" "contracts.yml: Contracts, samples and field policy" py-deps "$PY" tools/contracts/check_contracts.py ;;
      adr-numbers)
        if [ "$CI_MODE" = 1 ]; then
          if [ -n "${BASE_SHA:-}" ]; then run_check "$id" "contracts.yml: ADR numbers" - "$PY" tools/adr/check_adr_numbers.py --base "$BASE_SHA"
          else run_check "$id" "contracts.yml: ADR numbers" - "$PY" tools/adr/check_adr_numbers.py; fi
        elif git rev-parse -q --verify "$BASE^{commit}" >/dev/null; then
          run_check "$id" "contracts.yml: ADR numbers" - "$PY" tools/adr/check_adr_numbers.py --base "$BASE"
        else run_check "$id" "contracts.yml: ADR numbers" - "$PY" tools/adr/check_adr_numbers.py; fi ;;
      gitleaks)
        local range="$BASE..HEAD"
        git rev-parse -q --verify "$BASE^{commit}" >/dev/null || range="-1 HEAD"
        # this checkout, then the clone's main checkout (a lane worktree has no .tmp-session of its own)
        local common
        if [ "${AA_SKIP_GITLEAKS:-}" != 1 ]; then
          common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || common=""
          resolve_gitleaks "$ROOT" ${common:+"$(dirname "$common")"}
        fi
        run_check "$id" "secret-scan.yml: gitleaks (local copy)" bin:gitleaks "${GITLEAKS_EXE:-gitleaks}" git . --log-opts="--no-renames $range" -c .gitleaks.toml -i .gitleaksignore --redact --no-banner ;;
    esac
  done
}

# --- self-test -------------------------------------------------------------------------------------------------
self_test() {
  local fails=0 n=0 got rc
  ok() { n=$((n + 1)); echo "ok   $1"; }
  bad() { n=$((n + 1)); fails=$((fails + 1)); echo "FAIL $1"; }
  expect() { # expect <name> <mode> <ci> <expected ids, space separated> <files...>
    local name="$1" mode="$2" ci="$3" want="$4" got; shift 4
    got=$(printf '%s\n' "$@" | plan_checks "$mode" "$ci" | tr '\n' ' ' | sed 's/ $//')
    if [ "$got" = "$want" ]; then ok "$name"; else bad "$name"; echo "     want: $want"; echo "     got:  $got"; fi
  }
  local DOCS="docs-unit frontmatter prd-refs adr-index aws-multiline alarm-runbooks resource-ids gen-sections doc-map doc-owners required-docs code-refs audit-images docs-impact retired-phrases llms-repos weekdays spec-unit lane-unit spec-ids"
  local CONTRACTS="contracts-unit adr-unit contracts adr-numbers"
  local OPS="ops-unit ops-drills"
  local ALL="$DOCS markdownlint lychee $CONTRACTS $OPS lean-unit baseline-guard"
  # check selection
  expect "empty diff"                     fast 0 "lean-guard gitleaks" ""
  expect "README only"                    fast 0 "lean-guard gitleaks" README.md
  expect "settings.json is not docs"      fast 0 "lean-guard gitleaks" .claude/settings.json
  expect "catalog page"                   fast 0 "$DOCS markdownlint lychee lean-guard gitleaks" docs/README.md
  expect "journal page (lint ignores it)" fast 0 "$DOCS markdownlint lychee lean-guard gitleaks" docs/sessions/2026-10-27-x.md
  expect "skill file: no markdownlint"    fast 0 "$DOCS lychee lean-guard gitleaks" skill/aa-ship/SKILL.md
  expect "nested .claude md"              fast 0 "$DOCS lychee lean-guard gitleaks" .claude/agents/reviewer.md
  expect "steering"                       fast 0 "$DOCS lychee lean-guard gitleaks" .kiro/steering/db-schema.md
  expect "ADR: docs + contracts, unit tests" fast 0 "$DOCS markdownlint lychee $CONTRACTS lean-guard gitleaks" docs/adr/0016-deploy-any-time.md
  expect "contract json: unit tests"      fast 0 "$DOCS lychee $CONTRACTS lean-guard gitleaks" docs/contracts/crm.ops.v1.json
  expect "contract yaml: unit tests"      fast 0 "$DOCS lychee $CONTRACTS lean-guard gitleaks" docs/contracts/booking.openapi.yaml
  expect "templates json: docs unit tests" fast 0 "$DOCS lychee lean-guard gitleaks" docs/templates/frontmatter.schema.json
  expect "non-ASCII ADR name"             fast 0 "$DOCS markdownlint lychee $CONTRACTS lean-guard gitleaks" "docs/adr/0099-quyết-định.md"
  expect "name with spaces"               fast 0 "$DOCS markdownlint lychee lean-guard gitleaks" "docs/audits/a b/report c.md"
  expect "docs tool"                      fast 0 "$DOCS lychee lean-guard gitleaks" tools/docs/docslib.py
  expect "spec folder"                    fast 0 "$DOCS lychee lean-guard gitleaks" .kiro/specs/AA-1137-spec-trace/tasks.md
  expect "spec tool"                      fast 0 "$DOCS lychee lean-guard gitleaks" tools/spec/trace_check.py
  expect "adr tool"                       fast 0 "$CONTRACTS lean-guard gitleaks" tools/adr/check_adr_numbers.py
  expect "contracts tool"                 fast 0 "$CONTRACTS lean-guard gitleaks" tools/contracts/check_contracts.py
  expect "contracts workflow"             fast 0 "$CONTRACTS lean-guard gitleaks" .github/workflows/contracts.yml
  expect "docs-lint workflow"             fast 0 "$DOCS markdownlint lychee lean-guard gitleaks" .github/workflows/docs-lint.yml
  expect "markdownlint config"            fast 0 "$DOCS markdownlint lychee lean-guard gitleaks" .markdownlint-cli2.jsonc
  expect "untracked-by-CI tools"          fast 0 "lean-guard gitleaks" tools/finops/monthly_cost_report.py scripts/pre-push.sh
  expect "runbook page: docs + ops drills" fast 0 "$DOCS markdownlint lychee $OPS lean-guard gitleaks" docs/ops/runbooks/rds-restore.md
  expect "drill registry: docs + ops drills" fast 0 "$DOCS lychee $OPS lean-guard gitleaks" docs/ops/drills/drills.yaml
  expect "drill tool: ops drills only"    fast 0 "$OPS lean-guard gitleaks" tools/ops/drill_table.py
  expect "other ops tool: no ops drills"  fast 0 "lean-guard gitleaks" tools/ops/other_tool.py
  expect "lean guard tool: its unit tests" fast 0 "lean-unit baseline-guard lean-guard gitleaks" tools/repo/lean_guard.py
  expect "lean guard workflow"            fast 0 "lean-unit baseline-guard lean-guard gitleaks" .github/workflows/lean-guard.yml
  expect "gitleaks baseline: its guard"   fast 0 "baseline-guard lean-guard gitleaks" .gitleaksignore
  expect "lessons log: its Guard lint"    fast 0 "$DOCS lychee lessons lean-guard gitleaks" skill/aa-lessons/lessons.md
  expect "other lessons file: no lint"    fast 0 "$DOCS lychee lean-guard gitleaks" skill/aa-lessons/SKILL.md
  expect "ci: lessons left to docs-lint"  fast 1 "$DOCS lychee" skill/aa-lessons/lessons.md
  expect "full ignores the diff"          full 0 "$ALL lessons lean-guard gitleaks" README.md
  expect "ci: all checks, no lean-guard gitleaks"    full 1 "$ALL" ""
  # markdownlint target selection
  got=$(printf '%s\n' docs/README.md skill/x.md docs/no-such-file.md | md_targets | tr '\n' ' ')
  if [ "$got" = "docs/README.md " ]; then ok "md targets: existing changed docs pages"; else bad "md targets: got '$got'"; fi
  got=$(printf '%s\n' docs/README.md .markdownlint-cli2.jsonc | md_targets)
  if [ "$got" = 'docs/**/*.md' ]; then ok "md targets: config change lints everything"; else bad "md targets (config): got '$got'"; fi
  # failure propagation: a failing command lands in FAILED and the summary returns 1
  rc=0
  got=$( FAILED=(); SKIPPED=()
         CI_MODE=0 run_check stub "self-test step" - false >/dev/null
         echo "${#FAILED[@]}"; summarize >/dev/null || exit 1 ) || rc=$?
  if [ "$got" = 1 ] && [ "$rc" = 1 ]; then ok "a failing check blocks: FAILED=1, summary exit 1"; else bad "failing check: FAILED=$got, summary rc=$rc"; fi
  rc=0
  got=$( FAILED=(); SKIPPED=()
         CI_MODE=0 run_check stub "self-test step" - true >/dev/null
         echo "${#FAILED[@]}"; summarize >/dev/null || exit 1 ) || rc=$?
  if [ "$got" = 0 ] && [ "$rc" = 0 ]; then ok "a passing check: FAILED=0, summary exit 0"; else bad "passing check: FAILED=$got, summary rc=$rc"; fi
  rc=0
  got=$( FAILED=(); SKIPPED=()
         CI_MODE=0 run_check stub "self-test step" bin:aa-prepush-no-such-tool true >/dev/null
         echo "${#FAILED[@]}/${#SKIPPED[@]} $(summarize | tail -1)" ) || rc=$?
  case "$rc $got" in "0 0/1 pre-push: passed with 1 skipped"*"(CI still runs: stub)."*) ok "missing tool: skipped and named in the summary" ;;
    *) bad "missing tool: rc=$rc got '$got'" ;; esac
  rc=0
  got=$( FAILED=(); SKIPPED=()
         CI_MODE=1 run_check stub "self-test step" bin:aa-prepush-no-such-tool true >/dev/null
         echo "${#FAILED[@]}"; summarize >/dev/null || exit 1 ) || rc=$?
  if [ "$got" = 1 ] && [ "$rc" = 1 ]; then ok "--ci: a missing tool fails"; else bad "--ci missing tool: FAILED=$got rc=$rc"; fi
  # S281: gitleaks resolution skips a mise shim with no version set (it blocked every push) for the checked download
  local gl py
  gl=$(mktemp -d); py=$(command -v "$PY")
  mkdir -p "$gl/shims" "$gl/ws/.tmp-session/gitleaks-8301"
  printf '#!/bin/sh\necho "mise ERROR No version is set for shim: gitleaks" >&2\nexit 1\n' >"$gl/shims/gitleaks"
  printf '#!/bin/sh\necho "8.30.1"\n' >"$gl/ws/.tmp-session/gitleaks-8301/gitleaks"
  chmod +x "$gl/shims/gitleaks" "$gl/ws/.tmp-session/gitleaks-8301/gitleaks"
  # S294: HOME and the mise data dir point into $gl, so the machine's own mise install of the pin cannot answer
  got=$( PY="$py"; PATH="$gl/shims:/usr/bin:/bin"; HOME="$gl/home"; unset AA_GITLEAKS MISE_DATA_DIR XDG_DATA_HOME
         resolve_gitleaks "$gl/ws"; echo "$GITLEAKS_EXE" )
  if [ "$got" = "$gl/ws/.tmp-session/gitleaks-8301/gitleaks" ]; then ok "gitleaks: broken shim on PATH, the checked download is used"
  else bad "gitleaks resolution (download): got '$got'"; fi
  got=$( PY="$py"; PATH="$gl/shims:/usr/bin:/bin"; HOME="$gl/home"; unset AA_GITLEAKS MISE_DATA_DIR XDG_DATA_HOME
         resolve_gitleaks "$gl/none"; echo "$GITLEAKS_EXE|$GITLEAKS_NOTE" )
  case "$got" in "$gl/shims/gitleaks|"*) bad "gitleaks resolution picked the broken shim: '$got'" ;;
    *"No version is set for shim"*) ok "gitleaks: a broken shim is skipped and named" ;;
    *) bad "gitleaks resolution (shim only): got '$got'" ;; esac
  mkdir -p "$gl/home/.local/share/mise/installs/gitleaks/$GITLEAKS_VERSION"
  printf '#!/bin/sh\necho "8.30.1"\n' >"$gl/home/.local/share/mise/installs/gitleaks/$GITLEAKS_VERSION/gitleaks"
  chmod +x "$gl/home/.local/share/mise/installs/gitleaks/$GITLEAKS_VERSION/gitleaks"
  got=$( PY="$py"; PATH="$gl/shims:/usr/bin:/bin"; HOME="$gl/home"; unset AA_GITLEAKS MISE_DATA_DIR XDG_DATA_HOME
         resolve_gitleaks "$gl/none"; echo "$GITLEAKS_EXE" )
  if [ "$got" = "$gl/home/.local/share/mise/installs/gitleaks/$GITLEAKS_VERSION/gitleaks" ]; then
    ok "gitleaks: broken shim on PATH, the mise install of the pin is used"
  else bad "gitleaks resolution (mise install): got '$got'"; fi
  rm -rf "$gl"
  rc=0
  got=$( FAILED=(); SKIPPED=(); GITLEAKS_EXE=""; GITLEAKS_CRASH=""; GITLEAKS_NOTE="/x/shims/gitleaks: exit 1"
         unset AA_SKIP_GITLEAKS
         CI_MODE=0 run_check gitleaks "self-test step" bin:gitleaks true; echo "${#FAILED[@]}/${#SKIPPED[@]}"
         summarize >/dev/null || exit 1 ) || rc=$?
  case "$rc $got" in "1 "*"FAIL gitleaks: no working gitleaks"*"passed over: /x/shims/gitleaks: exit 1"*"AA_SKIP_GITLEAKS=1"*"1/0")
      ok "gitleaks: none working blocks the push, naming the candidates and the skip variable" ;;
    *) bad "gitleaks none working: rc=$rc got '$got'" ;; esac
  rc=0
  got=$( FAILED=(); SKIPPED=(); GITLEAKS_EXE=""; GITLEAKS_CRASH=""; GITLEAKS_NOTE="/x/shims/gitleaks: exit 1"
         AA_SKIP_GITLEAKS=1 CI_MODE=0 run_check gitleaks "self-test step" bin:gitleaks true
         echo "${#FAILED[@]}/${#SKIPPED[@]}"; summarize >/dev/null || exit 1 ) || rc=$?
  case "$rc $got" in "0 "*"gitleaks skipped (AA_SKIP_GITLEAKS=1)"*"0/1") ok "gitleaks: AA_SKIP_GITLEAKS=1 is an explicit, named skip" ;;
    *) bad "gitleaks AA_SKIP_GITLEAKS=1: rc=$rc got '$got'" ;; esac
  rc=0
  got=$( FAILED=(); SKIPPED=(); GITLEAKS_EXE="/x/gitleaks"; GITLEAKS_NOTE=""
         GITLEAKS_CRASH="gitleaks_resolve.py exit 2: Traceback"; unset AA_SKIP_GITLEAKS
         CI_MODE=0 run_check gitleaks "self-test step" bin:gitleaks true; echo "${#FAILED[@]}/${#SKIPPED[@]}"
         summarize >/dev/null || exit 1 ) || rc=$?
  case "$rc $got" in "1 "*"FAIL gitleaks: could not resolve gitleaks (gitleaks_resolve.py exit 2"*"1/0") ok "gitleaks: a crashed resolver blocks, never a skip" ;;
    *) bad "gitleaks resolver crash: rc=$rc got '$got'" ;; esac
  # resolve_gitleaks itself: a resolver that dies without its "no working gitleaks" answer sets GITLEAKS_CRASH
  local fake
  fake=$(mktemp -d)
  printf '#!/bin/sh\necho "Traceback (most recent call last)" >&2\necho "boom" >&2\nexit 2\n' >"$fake/py"
  chmod +x "$fake/py"
  got=$( PY="$fake/py"; resolve_gitleaks "$fake"; echo "${GITLEAKS_EXE}|${GITLEAKS_CRASH}" )
  case "$got" in "|gitleaks_resolve.py exit 2: boom") ok "gitleaks: resolver crash is reported as a crash" ;;
    *) bad "gitleaks resolver crash detection: got '$got'" ;; esac
  printf '#!/bin/sh\necho "no working gitleaks: install v8.30.1" >&2\nexit 1\n' >"$fake/py"
  got=$( PY="$fake/py"; resolve_gitleaks "$fake"; echo "${GITLEAKS_EXE}|${GITLEAKS_CRASH}" )
  if [ "$got" = "|" ]; then ok "gitleaks: the resolver's 'none working' answer is not a crash"
  else bad "gitleaks none-working answer read as a crash: got '$got'"; fi
  rm -rf "$fake"
  # hook input: a push that only deletes refs runs nothing
  local del="(delete) 0000000000000000000000000000000000000000 refs/heads/x 1111111111111111111111111111111111111111"
  rc=0; printf '%s\n' "$del" | hook_has_refs >/dev/null || rc=$?
  if [ "$rc" = 1 ]; then ok "hook input: deletion only -> nothing to push"; else bad "hook input deletion: rc=$rc"; fi
  rc=0; printf '%s\n' "refs/heads/x $(git rev-parse HEAD) refs/heads/x 0000000000000000000000000000000000000000" | hook_has_refs >/dev/null || rc=$?
  if [ "$rc" = 0 ]; then ok "hook input: a pushed ref -> checks run"; else bad "hook input push: rc=$rc"; fi
  rc=0; got=$(printf '%s\n' "$del" | bash "$SELF" --hook origin self-test 2>&1) || rc=$?
  if [ "$rc" = 0 ] && ! grep -q '^---- ' <<<"$got"; then ok "hook end to end: deletion only exits 0, no check run"
  else bad "hook end to end: rc=$rc output: $got"; fi
  # S272: git's repo-local variables are gone (a test that makes a temporary repo must not reach this one)
  got=$(env | grep -E "^($(git rev-parse --local-env-vars | paste -sd"|" -))=" || true)
  if [ -z "$got" ]; then ok "no GIT_DIR / GIT_WORK_TREE / GIT_INDEX_FILE in the environment"
  else bad "git repo-local variables still set: $(cut -d= -f1 <<<"$got" | paste -sd" " -)"; fi
  echo "self-test: $((n - fails))/$n passed"
  [ "$fails" = 0 ]
}

ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "pre-push: not in a git repo" >&2; exit 2; }
cd "$ROOT" || exit 2

if [ "$SELF_TEST" = 1 ]; then
  if self_test; then exit 0; else exit 1; fi
fi

# --- hook input: skip pure deletions, note when the pushed commit is not the checked-out one --------------------
if [ "$HOOK" = 1 ] && [ ! -t 0 ]; then
  hook_has_refs || exit 0
fi

# --- changed files ---------------------------------------------------------------------------------------------
BASE="${AA_PREPUSH_BASE:-origin/master}"
CHANGED=""
if [ "$MODE" = fast ]; then
  if git rev-parse -q --verify "$BASE^{commit}" >/dev/null; then
    # core.quotePath=false: a non-ASCII path must come out raw, not "docs/adr/\303\242.md", or no filter matches it
    CHANGED=$(git -c core.quotePath=false diff --name-only "$BASE...HEAD") || {
      echo "pre-push: git diff $BASE...HEAD failed (no merge base / shallow clone?); running every check."
      MODE=full; CHANGED=""
    }
  else
    echo "pre-push: $BASE not found (git fetch origin?); running every check."
    MODE=full
  fi
fi
if [ "$MODE" = fast ] && [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "pre-push: note: uncommitted changes; the checks read the working tree, not only the pushed commits."
fi

PLAN=$(printf '%s\n' "$CHANGED" | plan_checks "$MODE" "$CI_MODE")
if [ "$PLAN_ONLY" = 1 ]; then echo "mode: $MODE$([ "$CI_MODE" = 1 ] && echo ' (ci)')"; echo "$PLAN"; exit 0; fi

# --- tools -----------------------------------------------------------------------------------------------------
# Python: the venv scripts/install-hooks.sh creates (pins of tools/docs + tools/contracts requirements.txt), shared
# by every worktree through the common git dir; else $AA_PREPUSH_PYTHON; else python3 (CI: setup-python 3.12).
VENV_PY="$(git rev-parse --path-format=absolute --git-common-dir)/aa-prepush/venv/bin/python"
if [ -n "${AA_PREPUSH_PYTHON:-}" ]; then PY="$AA_PREPUSH_PYTHON"
elif [ "$CI_MODE" = 0 ] && [ -x "$VENV_PY" ]; then PY="$VENV_PY"
else PY=$(command -v python3 || command -v python) || { echo "pre-push: no python3 on PATH; run scripts/install-hooks.sh" >&2; exit 2; }; fi
"$PY" -c 'import jsonschema, referencing, yaml' 2>/dev/null || PY_DEPS_OK=0

echo "pre-push ($MODE$([ "$CI_MODE" = 1 ] && echo ', ci'); base $BASE): $(printf '%s\n' "$PLAN" | grep -c . || true) check(s)"
if [ -z "$PLAN" ]; then echo "pre-push: nothing to check."; exit 0; fi
TOTAL_START=$(date +%s%N)
run_planned
if summarize; then exit 0; else exit 1; fi
