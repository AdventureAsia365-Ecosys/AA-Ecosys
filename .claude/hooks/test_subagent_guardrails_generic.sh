#!/bin/bash
# Red-team table for the generic block of subagent-guardrails.sh (subagent-guardrails.d/00-generic.txt).
# Invented names only: the kit's template repo copies this file. Run: bash .claude/hooks/test_subagent_guardrails_generic.sh
H="$(dirname "$0")/subagent-guardrails.sh"; pass=0; fail=0
t(){ want=$1; shift; got=$(python3 -c 'import json,sys;print(json.dumps({"agent_id":"a1","tool_input":{"command":sys.argv[1]}}))' "$*" | "$H" >/dev/null 2>&1; echo $?); if [ "$got" = "$want" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "MISS want=$want got=$got :: $*"; fi; }
main(){ got=$(python3 -c 'import json,sys;print(json.dumps({"tool_input":{"command":sys.argv[1]}}))' "$*" | "$H" >/dev/null 2>&1; echo $?); if [ "$got" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "MISS main session refused :: $*"; fi; }
# a subagent must be refused (2)
t 2 git push origin main; t 2 git -C /x push -u origin b; t 2 git -c user.name=x push; t 2 git -C /x reset --hard; t 2 git branch -D foo
t 2 git clean -fd; t 2 git checkout .; t 2 git restore .; t 2 git rebase origin/main; t 2 git commit -m x --no-verify
t 2 gh pr merge 1; t 2 gh pr create --title x; t 2 gh pr ready 1; t 2 gh workflow run ci.yml; t 2 gh run rerun 1; t 2 gh secret set X
t 2 gh api -XPOST repos/x; t 2 gh api -X PATCH repos/x; t 2 gh api --method PUT x; t 2 gh api repos/x -f a=b; t 2 gh repo create x
t 2 terraform apply; t 2 terraform -chdir=x apply; t 2 terraform state rm x
t 2 aws ecs update-service --cluster c; t 2 aws --profile p --region r ecs update-service --cluster c
t 2 aws --profile p ecs execute-command --task t; t 2 aws --region r secretsmanager put-secret-value --secret-id x
t 2 aws iam get-role --role-name x; t 2 aws --profile p s3 rm s3://x; t 2 aws lambda invoke --function-name f out
t 2 aws ssm send-command --document-name d; t 2 aws ecr batch-delete-image --repository-name r
t 2 vercel rollback https://x.example.app; t 2 npx vercel promote https://x.example.app; t 2 vercel deploy --prod
# S310 hook test M5: whitespace, line continuations and option groups the regexes missed
t 2 $'git\tpush origin HEAD'; t 2 $'git \\\npush origin HEAD'; t 2 git  push origin HEAD; t 2 $'aws\tecs execute-command --cluster c'
t 2 git -C/x/wt push origin HEAD; t 2 git --work-tree /x push origin HEAD; t 2 git --git-dir /x/.git push origin HEAD
t 2 aws --profile=p ecs execute-command --cluster c --task t; t 2 aws --region=r ecs update-service --cluster c --service s
t 2 gh api -X=PUT repos/o/r/pulls/12/merge; t 2 gh api -X put repos/o/r/pulls/12/merge; t 2 gh api -X=POST repos/o/r/dispatches
t 2 gh api graphql -fquery='mutation{x}'; t 2 vercel --prod
t 2 vercel --scope t --prod; t 2 terraform -chdir envs/dev apply; t 2 tofu apply -auto-approve
# S310 M6 quick wins: quoting tricks, nested agent sessions, gh aliases
t 2 git '"push"' origin HEAD; t 2 "git pu''sh origin HEAD"; t 2 aws ecs '"execute-command"' --cluster c
t 2 claude -p 'tidy the docs'; t 2 cd /x \&\& claude -p hi; t 2 npx claude -p hi; t 2 bash -c "'claude -p hi'"
t 2 gh alias set mm "'pr merge'"; t 2 gh alias import aliases.yml; t 2 npm run deploy; t 2 make push; t 2 npm publish
# S310 M12: hooks switched off, shell start-up files written
t 2 git config core.hooksPath /dev/null; t 2 git config --unset core.hooksPath; t 2 git -C /x config core.HOOKSPATH x
t 2 echo X=1 \>\> \~/.zshrc; t 2 echo x \| tee -a \$HOME/.bashrc; t 2 sed -i s/a/b/ \~/.profile; t 2 cp x /home/u/.zshrc
# S310 SG-9: other remote writes
t 2 gh pr review 12 --approve; t 2 gh pr edit 12 --title x; t 2 gh pr comment 12 -b x; t 2 gh release create v1
t 2 gh release delete v1 --yes; t 2 gh issue create -t x; t 2 gh issue delete 3; t 2 vercel env rm FOO production --yes
t 2 vercel env add FOO; t 2 curl -X PUT -H "'Authorization: Bearer x'" https://api.github.com/repos/o/r/pulls/12/merge
t 2 curl https://api.github.com/repos/o/r/pulls/12/merge --request PUT; t 2 curl -d '{}' https://api.github.com/repos/o/r/issues
# S310 review B4: cheap gaps (aliases through -c, send-pack, vercel production targets, curl option groups, wrappers)
t 2 git -c alias.p=push p origin HEAD; t 2 git -c ALIAS.p=push p; t 2 git send-pack origin HEAD:refs/heads/main
t 2 git -C /x send-pack o HEAD; t 2 git -c core.hooksPath=/dev/null commit -m x; t 2 git config alias.p push
t 2 vercel --target production; t 2 vercel deploy --target=production; t 2 vercel ./web --prod; t 2 vercel /x/web --prod
t 2 curl -sd "'{}'" https://api.github.com/repos/o/r/issues; t 2 curl -sX PUT https://api.github.com/repos/o/r/pulls/1/merge
t 2 curl -X PUT https://API.GITHUB.COM/repos/o/r/pulls/1/merge; t 2 curl -XPOST https://Api.GitHub.com/repos/o/r/issues
t 2 curl https://api.github.com/repos/o/r/pulls/1/merge -sSX PUT; t 2 curl https://api.github.com/repos/o/r/issues -sd x
t 2 echo x \| xargs claude -p; t 2 echo x \| xargs -I{} claude -p {}; t 2 time claude -p hi; t 2 setsid claude -p hi
t 2 nohup claude -p hi; t 2 bash -c "'claude -p hi'"; t 2 sh -lc "'claude -p hi'"
# S310 review B4 follow-up: a separate-value global option (--work-tree X, --namespace X) before -c, send-pack, config
t 2 git --work-tree . -c alias.p=push p; t 2 git --namespace x -c alias.p=push p; t 2 git --work-tree . send-pack origin HEAD:main
t 2 git --work-tree . config core.hooksPath /dev/null; t 2 git --work-tree . -c core.hooksPath=/dev/null commit -m x
t 2 git --git-dir /x/.git config alias.p push; t 2 git --namespace x config --unset core.hooksPath
t 2 echo x \>\> \~u/.zshrc; t 2 cd \~ \&\& echo x \>\> .zshrc; t 2 echo x \>\> /home/u//.zshrc; t 2 echo x \>.bashrc
t 2 printf "'[core]\n\thooksPath = /dev/null\n'" \>\> .git/config; t 2 echo x \| tee -a \~/.gitconfig
# S310 review B3: hooksPath writes and removals are refused, reads pass (below)
t 2 git config core.hooksPath "''"; t 2 git config --global core.hooksPath /dev/null; t 2 git config set core.hooksPath x
t 2 git config --unset-all core.hooksPath; t 2 git config --file .git/config core.hooksPath x; t 2 git config --remove-section core
t 2 git config "'core.hooksPath'" /dev/null; t 2 git config core.hooks\\Path /dev/null
# a subagent may (0)
t 0 git status; t 0 git -C /x log --oneline; t 0 git commit -m msg; t 0 gh pr view 1; t 0 gh api repos/x; t 0 gh pr checks 1
t 0 aws --profile p ecs describe-services --cluster c; t 0 aws s3 cp a s3://b; t 0 terraform plan; t 0 vercel ls
t 0 python3 -m unittest discover -s tests
# near misses of the S310 rules stay open
t 0 git stash push -m wip; t 0 git --no-pager log --oneline; t 0 git commit -m "'chore: bump -nightly'"; t 0 git config user.name
t 0 grep -rn claude docs; t 0 cat .claude/settings.json; t 0 ls \~/.claude; t 0 cat \~/.zshrc; t 0 gh pr view 12 --comments
t 0 gh release list; t 0 gh issue view 3; t 0 gh alias list; t 0 vercel ls --prod; t 0 vercel env ls; t 0 npm run build
t 0 curl -s https://api.github.com/repos/o/r/pulls/12; t 0 make test; t 0 aws --profile=p ecs describe-services --cluster c
# S310 review B1: `-n` inside a commit message is text, not --no-verify (the repos only have pre-push hooks)
t 0 git commit -m "'chore: tidy -n flag docs'"; t 0 git commit -m "'fix: the -n option'" -m body; t 0 git commit -am wip
t 0 git commit -sm wip; t 0 git commit -m wip --no-edit; t 0 git log -n 5; t 0 git commit -n -m wip; t 0 git commit -anm wip
# S310 review B2 / B3: reads of the claude config and of core.hooksPath pass
t 0 grep -c claude \~/.claude.json; t 0 grep -rc claude docs; t 0 git config --get core.hooksPath; t 0 git config get core.hooksPath
t 0 git config --list; t 0 git config -l --show-origin; t 0 git config core.hooksPath; t 0 git config --get-regexp core
t 0 git -C /x config --get core.hooksPath; t 0 vercel build; t 0 vercel ls --prod; t 0 vercel inspect x --prod
t 0 curl -s https://api.github.com/repos/o/r/pulls/1; t 0 curl -sSL https://api.github.com/repos/o/r -o out.json; t 0 cat x.profile
t 0 echo x \>\> app.profile; t 0 cp a b/my.bashrc.bak
# the main session (no agent_id) is never refused by this hook
main git push origin main; main terraform apply; main claude -p hi; main gh pr review 12 --approve; main vercel --prod
main git config core.hooksPath .githooks; main curl -sX PUT https://api.github.com/x; main git -c alias.p=push p
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
