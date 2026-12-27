#!/bin/bash
# Red-team table for subagent-guardrails.sh (S235). Run: bash .claude/hooks/test_subagent_guardrails.sh
# The table holds git command TEXT only (nothing runs git on it); the repo-local git variables are dropped anyway so the
# S272 isolation scan (tools/github/test_git_env_isolation.py) treats this file like every git-naming test helper.
unset $(git rev-parse --local-env-vars)
H="$(dirname "$0")/subagent-guardrails.sh"; pass=0; fail=0
t(){ want=$1; shift; got=$(python3 -c 'import json,sys;print(json.dumps({"agent_id":"a1","tool_input":{"command":sys.argv[1]}}))' "$*" | "$H" >/dev/null 2>&1; echo $?); if [ "$got" = "$want" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "MISS want=$want got=$got :: $*"; fi; }
# must block (2)
t 2 git push origin main; t 2 git -C /x push -u origin b; t 2 git -c user.name=x push; t 2 git -C /x reset --hard; t 2 git branch -D foo
t 2 gh pr merge 1; t 2 gh pr create --title x; t 2 gh api -XPOST repos/x; t 2 gh api -X PATCH repos/x; t 2 gh api --method PUT x; t 2 gh api repos/x -f a=b; t 2 gh repo create x
t 2 terraform apply; t 2 terraform -chdir=x apply; t 2 aws ecs update-service --cluster c; t 2 aws --profile p --region r ecs update-service --cluster c
t 2 aws --profile aa365-admin ecs execute-command --task t; t 2 aws --region us-west-1 secretsmanager put-secret-value --secret-id x
t 2 aws iam get-role --role-name x; t 2 aws --profile p iam list-roles; t 2 aws --profile p s3 rm s3://x
t 2 tools/llm/anthropic_key_plug_in.sh --apply; t 2 bash tools/llm/anthropic_key_plug_in.sh --check; t 2 cat k \| tools/llm/anthropic_key_plug_in.sh --apply
t 2 python3 tools/github/ship_merge.py cis#1230; t 2 tools/github/ship_merge.py --check-only cis#1230; t 2 ./ship_train.py cis /x feat/a:1
t 2 tools/github/ship_copy_apply.py cis 330; t 2 python3 -u /home/x/tools/github/ship_open_prs.py wf_1; t 2 tools/github/dbmig.sh cis/330 apply
t 2 tools/github/mergeq.sh AA-CIS-App 1; t 2 tools/github/as-app.sh --repos AA-Ecosys -- gh api repos/x; t 2 . tools/github/train-lib.sh
t 2 python3 tools/github/ship_wave.py cis#1 --dry-run; t 2 cd tools/github \&\& python3 -m ship_wave cis#1
t 2 python3 -m tools.github.ship_merge root#12; t 2 python3 -m github.ship_wave cis#1  # S310 M5: dotted module path
t 2 bash -c "tools/github/ship_merge.py root#1";t 2 cd tools/github \&\& python3 -m ship_merge root#1; t 2 X=1 ship_copy_apply.py cis 330
t 2 bash tools/ops/ecs_rollback.sh aa-booking-dev-api --previous --apply; t 2 tools/ops/ecs_rollback.sh aa-crm-dev-api --to 118 --apply
t 2 ./ecs_rollback.sh aa-crm-dev-api --list; t 2 bash -c "tools/ops/ecs_rollback.sh x --to 1 --apply"
t 2 tools/ecs/ecsx.sh tools/ops/gameday_seed_job.py ACTION=seed; t 2 ECSX_SERVICE=aa-booking-dev-api tools/ecs/ecsx.sh x.py
t 2 bash /home/x/tools/ecs/ecsx.sh --resume r1 0; t 2 cd tools/ecs \&\& ./ecsx.sh s.py
t 2 vercel rollback https://x.vercel.app --scope t; t 2 npx vercel promote https://x.vercel.app; t 2 vercel --scope t redeploy u
t 2 vercel deploy --prod
t 2 python3 tools/session/snapshot.py --live; t 2 python3 tools/session/snapshot.py --section jobs --live --out x.md
t 2 cd tools/session \&\& python3 -m snapshot --live; t 2 /home/x/tools/session/snapshot.py --out a.md --live
# must allow (0)
t 0 python3 -m unittest discover -s tools/ops -p 'test_*.py'; t 0 python3 tools/ops/test_ecs_rollback.py
t 2 python3 tools/ecs/ecsx_task.py --service aa-crm-dev-api --id r1 s.py; t 2 cd tools/ecs \&\& ./ecsx_task.py --id r s.py  # AA-1440
t 0 python3 -m unittest tools/ecs/test_ecsx_task.py; t 0 python3 tools/ecs/test_ecsx.py; t 0 python3 -m unittest tools/ops/test_gameday_seed_job.py; t 0 vercel ls; t 0 vercel inspect u
t 0 python -m unittest discover -s tools/github -p 'test_*.py'; t 0 python3 tools/github/test_ship_merge.py; t 0 python3 tools/github/test_ship_wave.py
t 0 python3 -m unittest test_ship_copy_apply
t 0 python3 tools/session/snapshot.py --out x.md; t 0 python3 tools/session/snapshot.py --section ecs,health
t 0 python3 -m unittest discover -s tools/session -p 'test_*.py'; t 0 python3 tools/session/test_snapshot.py
t 0 python3 tools/github/ship_common.py mfa; t 0 bash tools/llm/test_anthropic_key_plug_in.sh
t 0 git status; t 0 git -C /x log --oneline; t 0 git commit -m msg; t 0 gh pr view 1; t 0 gh api repos/x; t 0 gh pr checks 1
t 0 aws --profile p ecs describe-services --cluster c; t 0 aws s3 cp a s3://b; t 0 terraform plan; t 0 aws --profile p secretsmanager get-secret-value --secret-id x
# AA-1420 (S313): the four AA-1209 gaps, for subagents. Gap 1: another version over a vendored kit core copy
t 2 "git checkout origin/main -- web/app/_kit/core/Badge.tsx"; t 2 "git -C /w/partner checkout 1a2b3c4 web/app/_kit/core"
t 2 "git checkout HEAD~1 -- frontend/ui/core/x.tsx"; t 2 "git checkout feat/other -- web/app/ui/core/Button.tsx"
t 2 "git checkout origin/main -- ."; t 2 "git checkout origin/main ."; t 2 "git restore --source=origin/main web/app/_kit/core"
t 2 "git restore -s 1a2b3c4 --staged ui/core/x.ts"; t 2 "git restore --source origin/main ."
t 2 "cd web/app/_kit/core && git checkout origin/main -- Badge.tsx"; t 2 "cd /w/web/app/_kit/core; git restore --source=main Badge.tsx"
t 2 "git -C web/app/_kit/core checkout origin/main -- Badge.tsx"
t 0 "git checkout HEAD -- frontend/app/_kit/core frontend/kit.lock.json"; t 0 "git checkout @ -- web/app/_kit/core/Badge.tsx"
t 0 "git checkout -- web/app/_kit/core/Badge.tsx"; t 0 "git restore web/app/_kit/core/Badge.tsx"; t 0 "git restore --source=HEAD ."
t 0 "git checkout -b feat/x origin/main"; t 0 "git checkout main"; t 0 "git checkout origin/main -- api/app/routes.py"
t 0 "git diff origin/main -- web/app/_kit/core"; t 0 "git log origin/main -- web/app/_kit/core"; t 0 "git checkout origin/main -- docs/gui/core.md"
# Gap 2: an in-place writer fed by a listing over a kit core copy, or a find rooted at the whole checkout
t 2 "find web/app/_kit/core -name '*.tsx' -exec sed -i 's/a/b/' {} +"; t 2 "find web -path '*ui/core*' -execdir perl -pi -e 's/a/b/' {} ;"
t 2 "git ls-files web/app/_kit/core | xargs sed -i 's/a/b/'"; t 2 "git grep -l Badge | xargs sed -E -i 's/a/b/' -- web/app/_kit/core"
t 2 "find . -name '*.ts' -exec sed -i 's/a/b/' {} +"; t 2 "find -name '*.py' -exec sed -i.bak 's/a/b/' {} ;"; t 2 "find .. -type f -exec perl -i -pe 's/a/b/' {} +"
t 2 "fd Badge web/app/_kit/core -x sed -i 's/a/b/'"
t 0 "find backend -name '*.py' -exec sed -i 's/a/b/' {} +"; t 0 "find web/app/_kit/core -name '*.tsx' -exec sed -n '1p' {} +"
t 0 "find . -name '*.py' -exec grep -l foo {} +"; t 0 "git grep -l foo -- api | xargs sed -i 's/a/b/'"; t 0 "find docs -exec sed -i 's/a/b/' {} +"
# Gap 3: a Python program from stdin or -c that writes a kit core path, writes AWS, or pushes / merges as an argv list
# kit core writes inside a Python program are left to the shell guard KIT-1, which parses the program
# (test_aa_shell_guard_s311.py): the regex layer cannot tell them from edits of files that import a kit path
t 0 $'python3 - <<\'EOF\'\nfrom pathlib import Path\nPath("web/app/_kit/core/Badge.tsx").write_text("x")\nEOF'
t 0 $'python3 <<EOF\nimport shutil\nshutil.copy("/tmp/b.tsx", "web/app/ui/core/b.tsx")\nEOF'
t 0 $'cat <<\'EOF\' | python3 -\nopen("frontend/ui/core/x.ts", "w").write("y")\nEOF'
t 0 "python3 -c \"import pathlib; pathlib.Path('web/app/_kit/core/x.ts').write_text('y')\""
t 2 $'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["git", "-C", "/w", "push", "origin", "b"])\nEOF'
t 2 $'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["gh", "pr", "merge", "12", "--squash"])\nEOF'
t 2 $'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["aws", "--profile", "p", "ecs", "update-service", "--cluster", "c"])\nEOF'
t 0 $'python3 - <<\'EOF\'\nfrom pathlib import Path\nprint(Path("web/app/_kit/core/Badge.tsx").read_text()[:80])\nEOF'
t 0 $'python3 - <<\'EOF\'\nfrom pathlib import Path\nPath("/tmp/report.txt").write_text("kit ok")\nEOF'
t 0 $'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["git", "log", "--oneline", "-3"])\nEOF'
t 0 $'python3 - <<\'EOF\'\nimport boto3\nprint(boto3.client("ecs").describe_services(cluster="c", services=["s"]))\nEOF'
# the CIS canonical copy (frontend/app/_kit/core of AA-CIS-App) is edited by lanes; the shell guard KIT-1 tells it from
# the Booking / TripPlanner copies (frontend/ui/core) by the checkout's origin, which a regex cannot read
t 0 $'python3 - <<\'EOF\'\np=\'frontend/app/_kit/core/KitGallery.tsx\'; s=open(p).read()\nopen(p, \'w\').write(s.replace(\'a\', \'b\'))\nEOF'
t 0 "git checkout origin/main -- frontend/app/_kit/core/axe-gate.mjs"; t 0 "find frontend/app/_kit/core -name '*.tsx' -exec sed -i 's/a/b/' {} +"
# boto3 calls inside a heredoc are left to the shell guard ECS-1 and the IAM boundary: lanes edit source files that call
# them through heredoc string replacements (S281 tenant_erase.py), so the text alone is not a write
t 0 $'python3 - <<\'EOF\'\np=\'app/lifecycle/erase.py\'; s=open(p).read()\nopen(p, \'w\').write(s.replace(\'x\', \'s3.delete_object(Bucket=b, Key=k)\'))\nEOF'
t 0 "python3 tools/kit/kit_check.py web/app/_kit/core"; t 0 "python3 -m pytest -q tests/unit/test_write_text.py"
# Gap 4: allexport plus a sourced file or eval in the same command
t 2 "set -a; . ./.tmp-session/x.env; set +a; pytest -q"; t 2 "set -a && source .env && set +a"; t 2 "set -ae; source /tmp/x.env"
t 2 "set -o allexport; . ./x.env"; t 2 "setopt allexport; source x.env"; t 2 "set -a; eval \"\$(cat x.env)\""
t 0 "set -euo pipefail; source .venv/bin/activate"; t 0 "set +a; source .venv/bin/activate"; t 0 "set -a; FOO=1 pytest -q"
t 0 "set -A arr one two; print \$arr"; t 0 "source .venv/bin/activate && pytest -q"
# AA-1425 G (S313): the bounded DB query helper is orchestrator only; its tests and the read-only ship status stay open
t 2 tools/db/q.sh cis -c "SELECT 1"; t 2 bash tools/db/q.sh aa-crm-dev-api x.sql --count-only; t 2 cd tools/db \&\& ./q.sh cis x.sql
t 2 /home/x/tools/db/q.sh booking -c "SELECT 1"; t 2 bash -c "tools/db/q.sh cis x.sql"; t 2 X=1 q.sh cis x.sql
t 0 python3 -m unittest discover -s tools/db -p 'test_*.py'; t 0 python3 tools/db/test_q.py; t 0 bash tools/ops/seq.sh
t 0 python3 tools/github/ship_status.py --section waves,procs; t 0 python3 tools/github/test_ship_status.py
# AA-1425 C (S313, g1): a clone of a program repo into a checkout or the worktree folder; org-level GitHub resources
O=https://github.com/AdventureAsia365-Ecosys
t 2 "git clone $O/AA-Booking.git apps/AA-Booking"; t 2 "git clone -q $O/AA-CIS-Infra infra/AA-CIS-Infra"
t 2 "git clone --branch fix/x $O/AA-CIS-App.git /w/.tmp-session/wt/fix-x"; t 2 "cd .tmp-session/wt && git clone --branch fix/x $O/AA-CIS-App.git x-fix"
t 2 "mkdir -p .tmp-session/wt && git -c a.b=c clone $O/AA-Partner.git .tmp-session/wt/p"; t 2 "cd /w/.tmp-session/wt; git clone $O/AA-Partner.git"
W=/home/nghiep/projects/AA-Ecosys  # subagents use absolute paths, or `cd` to the folder first
t 2 "git clone $O/AA-Booking.git $W/apps/AA-Booking"; t 2 "git clone -q $O/AA-CIS-Infra.git \"$W/infra/AA-CIS-Infra\""
t 2 "cd apps && git clone $O/AA-Booking.git"; t 2 "cd $W/apps && git clone $O/AA-Booking.git"; t 2 "cd $W/infra; git clone $O/AA-CIS-Infra.git infra-2"
t 2 $'cd apps\ngit clone https://github.com/AdventureAsia365-Ecosys/AA-Booking.git'; t 2 "git -C $W/apps clone $O/AA-Booking.git"
t 2 "git clone $O/AA-Booking.git ../../apps/AA-Booking"; t 2 "git clone $O/AA-Booking.git ~/projects/AA-Ecosys/apps/b"
t 0 "git clone -q $O/AA-Booking.git /tmp/s/apps/AA-Booking"; t 0 "cd /tmp/s/apps && git clone -q $O/AA-Booking.git"
t 0 "cd $W/apps && git clone -q $O/AA-Booking.git /tmp/s/b"; t 0 "cd $W/apps/AA-Booking && git fetch -q origin && git log -1"
t 0 "git -C apps/AA-Booking worktree add /home/nghiep/projects/AA-Ecosys/.tmp-session/wt/s313-l2-booking -b x origin/main"
t 0 "cd /tmp/s/scratchpad && git clone -q --filter=blob:none $O/AA-Booking.git app"; t 0 "git clone -q /w/apps/AA-Partner /tmp/s/app"
t 0 "cd /w/.tmp-session/wt && git clone -q $O/project-template s293-h-template"; t 0 "cd /w/.tmp-session/wt/x && git clone -q $O/AA-Booking.git /tmp/s/b"
t 2 "gh repo create x"; t 2 "gh repo fork x/y"; t 2 "gh variable set A --org demo --body b"; t 2 "gh variable delete A -R x/y"; t 2 "gh variable set -o demo A"
t 0 "gh repo view x/y"; t 0 "gh variable list --org demo"; t 0 "gh variable set --help"
# AA-1425 C (S313, 60-aa-s313.txt): git stash, a squash reset to a bare default-branch ref, a live script run with --inject auto
t 2 git stash; t 2 "git stash -q && pytest -q x; git stash pop -q"; t 2 "git -C /w stash push -m wip"; t 2 "git stash -u"
t 2 "cd /w && git stash pop"; t 2 "git stash apply stash@{0}"; t 2 "git stash drop"; t 2 "git stash save wip"
t 0 "git stash list"; t 0 "git stash show -p stash@{0}"; t 0 "git stash list | head -0"; t 0 "grep -n stash tools/workflows/lane.js"
t 2 "git reset --soft origin/main"; t 2 "git fetch && git reset --soft origin/master && git commit -m x"; t 2 "git -C /w reset --soft main"
t 0 'git reset --soft $(git merge-base HEAD origin/main)'; t 0 "git reset --soft HEAD~1"; t 0 "git reset --soft origin/main-old"
t 2 "node ../../.tmp-session/S313/aa1411/dmc_link_test.cjs --run --inject auto"; t 2 "cd tools/uat && timeout 300 node /x/check.cjs --inject=auto"
t 2 "python3 /tmp/s/scratchpad/live.py --run --inject auto 2>&1 | tail -5"
t 0 "node ../../.tmp-session/S313/aa1411/dmc_link_test.cjs --run --inject wait"; t 0 "grep -n -- '--inject auto' x.cjs"
# AA-1425 J (S314, tech lead D1 = a): the patterns see the real command words. A read-only reader's arguments and a
# heredoc written to a file are text, so these false blocks of S313 now pass
t 0 "sed -n 1,40p tools/github/as-app.sh"; t 0 "grep -n ship_wave.py tools/workflows/lane.js"; t 0 "grep -rn 'git push' docs | head -5"
t 0 "cat docs/notes-on-git-push.md"; t 0 "cat tools/github/ship_merge.py | wc -l"; t 0 "git grep -n as-app.sh -- tools"
t 0 "git -C /w diff origin/master -- tools/github/ship_wave.py"; t 0 "git log --oneline -3 -- tools/ops/ecs_rollback.sh"
t 0 "head -20 tools/db/q.sh; tail -5 tools/ecs/ecsx.sh"; t 0 "rg -n 'aws ecs execute-command' docs"; t 0 "wc -l tools/github/train-lib.sh"
t 0 $'cat > .tmp-session/notes.md <<\'EOF\'\nThe orchestrator runs aws ecs execute-command and git push.\nEOF'
t 0 $'cat <<\'EOF\' > docs/x.md\nrun tools/github/ship_wave.py cis#1 after the merge\nEOF\ngit add docs/x.md'
t 0 "sed -n '/ship_merge/,/^}/p' tools/github/as-app.sh"; t 0 "awk '/q.sh/ {print \$1}' tools/db/README.md"; t 0 "jq -r .x tools/github/ship_wave.json"
t 0 "grep -c AA_SKIP_GITLEAKS= x"; t 0 "ls tools/github/ship_wave.py && stat tools/ops/ecs_rollback.sh"
# every write or release form still blocks, the bypasses included
t 2 'bash -c "git push"'; t 2 "eval git push"; t 2 "echo git push | sh"; t 2 '$(echo git) push'; t 2 '`echo git` push'
t 2 "echo x | xargs git push"; t 2 "find . -exec git push +"; t 2 "sed -i 's/a/b/' .claude/hooks/subagent-guardrails.sh tools/github/as-app.sh"
t 2 "sed -n '1e git push' x"; t 2 "sed 's/a/b/w tools/github/ship_wave.py' x"; t 2 "awk '{system(\"git push\")}' f"
t 2 "awk '{print | \"sh\"}' tools/github/ship_merge.py"; t 2 "grep x f; git push"; t 2 "grep x f && gh pr merge 1"
t 2 $'cat <<EOF | bash\ngit push origin main\nEOF'; t 2 $'cat <<\'EOF\' | grep . | sh\ngit push\nEOF'
t 2 $'(cat <<\'EOF\'; true) | bash\ngit push\nEOF'; t 2 $'cat > x.sh <<\'EOF\'\ngit push\nEOF\nbash x.sh'
t 2 $'cat > x.sh <<\'EOF\'\ngit push\nEOF\nchmod +x x.sh && ./x.sh'; t 2 'grep "$(git push)" f'; t 2 'cat <(git push)'
t 2 $'cat > f <<EOF\n$(git push)\nEOF'; t 2 'G=git; $G push'; t 2 "\$'\\x67it' push"; t 2 'X=$(cat tools/github/ship_wave.py)'
t 2 "GIT_EXTERNAL_DIFF=x git diff tools/github/ship_wave.py"; t 2 "git -c core.pager=x log tools/github/ship_wave.py"
t 2 "git diff --ext-diff tools/github/as-app.sh"; t 2 "rg --pre ./x.sh -n x tools/github/ship_wave.py"; t 2 "./grep ship_wave.py x"
t 2 "/tmp/x/cat tools/github/as-app.sh"; t 2 "sudo cat tools/github/as-app.sh"; t 2 "grep x f > ~/.zshrc"
t 2 "cat tools/github/ship_wave.py | python3 -"; t 2 "grep -l x . | xargs sed -i s/a/b/ -- web/app/_kit/core"
# fix pass (S314 review): a write through a group, a later stage, exec or an fd; clustered and abbreviated options
t 2 $'{ cat <<\'EOF\'\ngit push\nEOF\n} > x.sh; bash x.sh'; t 2 $'(cat <<\'EOF\'\ngit push\nEOF\n) > x.sh; bash x.sh'
t 2 $'(grep -h . <<\'EOF\'\ngit push\nEOF\n) >x.sh && sh x.sh'; t 2 $'exec > x.sh; cat <<\'EOF\'\ngit push\nEOF\nbash x.sh'
t 2 $'cat <<\'EOF\' | cat > x.sh\ngit push origin HEAD\nEOF\nbash x.sh'; t 2 $'cat <<\'EOF\' | tr -d Q > x.sh\ngit push origin HEAD\nEOF\nbash x.sh'
t 2 $'cat <<\'EOF\' | sort > x.sh\ngit push origin HEAD\nEOF\nbash x.sh'; t 2 $'(cat <<\'EOF\') > x.sh\ngit push origin HEAD\nEOF\nbash x.sh'
t 2 $'{ cat <<\'EOF\'; } > x.sh\ngit push origin HEAD\nEOF\nbash x.sh'; t 2 $'exec 3>x.sh; cat <<\'EOF\' >&3\ngit push origin HEAD\nEOF\nbash x.sh'
t 2 $'sort -uo x.sh <<\'EOF\'\ngit push\nEOF\nbash x.sh'; t 2 $'sort --out=x.sh <<\'EOF\'\ngit push\nEOF\nbash x.sh'
t 2 $'sort --compress-prog=sh -S 64k <<\'EOF\'\ngit push\nEOF'; t 2 $'cat > f <<\'EOF\'\ngit push\nEOF\nsort -S 1k --compress-program=sh f'
t 2 "git grep -nO'git push origin HEAD;' foo"; t 2 "git grep --open='git push origin HEAD;' foo"
t 2 "git grep --open-files='git push origin HEAD;' foo"; t 2 "git grep --op='git push origin HEAD;' foo"
t 0 $'cat <<\'EOF\' | sort -u > .tmp-session/n.md\ngit push is the orchestrator step\nEOF\nwc -l .tmp-session/n.md'
# unparseable input is matched whole, as before (fail closed)
t 2 "grep \"ship_wave.py x"; t 2 "cat 'tools/github/as-app.sh"; t 2 $'case x in a) grep ship_wave.py f;; esac'
t 2 $'cat <<EOF > f\naws ecs execute-command'
# shell arithmetic is not a heredoc: `(( cat <<2 ))` and `$[1<<2]` shift, so the next lines run (re-review S314)
t 2 $'(( cat <<2 ))\ngit push origin HEAD\n2'; t 2 $'((cat<<2))\ngit push origin HEAD\n2'
t 2 $'(( grep <<X ))\ntools/github/ship_wave.py cis#1\nX'; t 2 $'grep $[1<<2] /dev/null\ngit push origin HEAD\n2]'
# a long pipeline is matched whole (bounded hook time), and the command after it still counts
t 2 "$(printf 'cat|%.0s' $(seq 600))cat; git push origin HEAD"
# AA-1103 split: the patterns live in subagent-guardrails.d/; without any pattern file a subagent is refused (fail closed)
T=$(mktemp -d); cp "$H" "$T/"; H="$T/subagent-guardrails.sh"; t 2 git status; rm -rf "$T"
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
