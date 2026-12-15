#!/bin/bash
# Red-team table for subagent-mcp-guardrails.sh: a subagent may call only MCP tools that read (deny by default), and
# the main session (no agent_id) is refused only for a GitHub repository create / fork / delete. Invented arguments only: the kit's template repo copies this file.
# Run: bash .claude/hooks/test_subagent_mcp_guardrails.sh
H="$(dirname "$0")/subagent-mcp-guardrails.sh"; pass=0; fail=0
t(){ want=$1; tool=$2; got=$(python3 -c 'import json,sys;print(json.dumps({"agent_id":"a1","tool_name":sys.argv[1],"tool_input":{}}))' "$tool" | "$H" >/dev/null 2>&1; echo $?); if [ "$got" = "$want" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "MISS want=$want got=$got :: $tool"; fi; }
main(){ got=$(python3 -c 'import json,sys;print(json.dumps({"tool_name":sys.argv[1],"tool_input":{}}))' "$1" | "$H" >/dev/null 2>&1; echo $?); if [ "$got" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "MISS main session refused :: $1"; fi; }
main2(){ got=$(python3 -c 'import json,sys;print(json.dumps({"tool_name":sys.argv[1],"tool_input":{}}))' "$1" | "$H" >/dev/null 2>&1; echo $?); if [ "$got" = 2 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "MISS main session let through :: $1"; fi; }
# every session: a new, forked or deleted repository is the tech lead's call
for x in create fork delete; do main2 "mcp__plugin_github_github__${x}_repository"; main2 "mcp__github__${x}_repository"; t 2 "mcp__plugin_github_github__${x}_repository"; done
main mcp__plugin_github_github__create_branch; main mcp__plugin_github_github__search_repositories; main mcp__plugin_github_github__create_or_update_file
# a subagent must be refused (2): GitHub, Linear, Notion, Vercel, Atlassian (the old blocklist)
t 2 mcp__plugin_github_github__merge_pull_request; t 2 mcp__plugin_github_github__create_pull_request
t 2 mcp__plugin_github_github__push_files; t 2 mcp__plugin_github_github__issue_write
t 2 mcp__claude_ai_Linear__save_issue; t 2 mcp__claude_ai_Linear__save_comment; t 2 mcp__claude_ai_Linear__delete_comment
t 2 mcp__claude_ai_Notion__notion-update-page; t 2 mcp__claude_ai_Notion__notion-create-pages
t 2 mcp__claude_ai_Vercel__create_deployment; t 2 mcp__claude_ai_Vercel__request_promote; t 2 mcp__claude_ai_Vercel__edit_project_env
t 2 mcp__claude_ai_Atlassian__addOrEditJiraIssueComment; t 2 mcp__claude_ai_Atlassian__transitionJiraIssue
# deny by default: write tools of servers the old blocklist never named, and write tools it missed
t 2 mcp__claude_ai_Google_Drive__create_file; t 2 mcp__claude_ai_Google_Drive__update_file
t 2 mcp__claude_ai_Google_Drive__trash_file; t 2 mcp__claude_ai_Google_Drive__share_file; t 2 mcp__claude_ai_Google_Drive__copy_file
t 2 mcp__claude_ai_Google_Sheets__update_values; t 2 mcp__claude_ai_Google_Sheets__append_values
t 2 mcp__claude_ai_Google_Sheets__batch_clear_values; t 2 mcp__claude_ai_Google_Docs__update_doc
t 2 mcp__claude_ai_Figma__use_figma; t 2 mcp__claude_ai_Figma__create_new_file; t 2 mcp__claude_ai_Figma__upload_assets
t 2 mcp__sentry__update_issue; t 2 mcp__sentry__create_project; t 2 mcp__sentry__delete_alert_rule
t 2 mcp__claude-artifacts__publish_version; t 2 mcp__claude-artifacts__publish_files; t 2 mcp__claude-artifacts__edit_version
t 2 mcp__claude-artifacts__delete_artifact; t 2 mcp__claude-artifacts__db_write; t 2 mcp__claude-artifacts__reply_comment
t 2 mcp__claude_ai_Claude_Docs__batch; t 2 mcp__claude_ai_Claude_Docs__update; t 2 mcp__claude_ai_Claude_Docs__create
t 2 mcp__claude_ai_Claude_Docs__delete
t 2 mcp__claude_ai_Notion__notion-calendar-create-events; t 2 mcp__claude_ai_Notion__notion-calendar-cancel-events
t 2 mcp__claude_ai_Notion__notion-calendar-update-events; t 2 mcp__claude_ai_Notion__notion-link-meeting-note-to-calendar-event
t 2 mcp__claude_ai_Notion__notion-resolve-suggested-edit; t 2 mcp__claude_ai_Notion__notion-complete-mcp-setup
t 2 mcp__claude_ai_Gmail__send_message; t 2 mcp__claude_ai_Gmail__create_draft
t 2 mcp__claude_ai_Vercel__buy_domain; t 2 mcp__claude_ai_Vercel__sandbox_desktop_run; t 2 mcp__claude_ai_Vercel__fork_drive
t 2 mcp__claude_ai_Vercel__reply_to_board_thread; t 2 mcp__claude_ai_Vercel__authorize_team_access
t 2 mcp__claude_ai_Vercel__generate_ai_gateway_text; t 2 mcp__claude_ai_Vercel__schedule_board_message
t 2 mcp__claude_ai_Vercel__manage_board_task; t 2 mcp__claude_ai_Vercel__request_rollback
t 2 mcp__claude_ai_Vercel__get_or_create_drive; t 2 mcp__claude_ai_Vercel__get_access_to_vercel_url
t 2 mcp__claude_ai_Linear__merge_diff; t 2 mcp__claude_ai_Linear__request_linear_review
t 2 mcp__claude_ai_Atlassian__createJiraIssue; t 2 mcp__claude_ai_Atlassian__executeWrite
t 2 mcp__claude_ai_Atlassian__executeDestructive; t 2 mcp__claude_ai_Atlassian__addGraphContext
t 2 mcp__github__merge_pull_request; t 2 mcp__claude_ai_Canva__create_design
t 2 mcp__claude_ai_Claude_Data__share_live_queries; t 2 mcp__claude_ai_Claude_Data__certify_query
t 2 mcp__claude_ai_Slack__slack_send_message; t 2 mcp__example_server__do_something; t 2 not_an_mcp_tool; t 2 mcp__x__
# a subagent may read (0)
t 0 mcp__plugin_github_github__get_pull_request; t 0 mcp__claude_ai_Linear__get_issue; t 0 mcp__claude_ai_Linear__list_comments
t 0 mcp__claude_ai_Linear__list_issues; t 0 mcp__claude_ai_Notion__notion-fetch; t 0 mcp__claude_ai_Notion__notion-search
t 0 mcp__claude_ai_Notion__notion-get-context; t 0 mcp__claude_ai_Notion__notion-calendar-list-events
t 0 mcp__claude_ai_Google_Drive__read_file_content; t 0 mcp__claude_ai_Google_Drive__download_file_content
t 0 mcp__claude_ai_Google_Sheets__get_values; t 0 mcp__claude_ai_Figma__get_screenshot; t 0 mcp__sentry__search_issues
t 0 mcp__sentry__whoami; t 0 mcp__claude-artifacts__read_artifact; t 0 mcp__claude-artifacts__guide
t 0 mcp__claude_ai_Atlassian__getJiraIssue; t 0 mcp__claude_ai_Atlassian__searchJiraIssuesUsingJql
t 0 mcp__claude_ai_Atlassian__executeRead; t 0 mcp__claude_ai_Atlassian__discover
t 0 mcp__claude_ai_Vercel__list_deployments; t 0 mcp__claude_ai_Vercel__get_project; t 0 mcp__claude_ai_Vercel__get_deployment
t 0 mcp__claude_ai_Claude_Docs__read; t 0 mcp__claude_ai_Claude_Docs__query; t 0 mcp__claude_ai_Claude_Docs__export
t 0 mcp__aws-knowledge__aws___search_documentation
# the main session is never refused by this hook
main mcp__claude_ai_Linear__save_issue; main mcp__plugin_github_github__merge_pull_request
main mcp__claude_ai_Gmail__send_message; main mcp__claude-artifacts__publish_version; main mcp__example_server__do_something
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
