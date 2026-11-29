# Triggering worker
curl -X POST -H "Authorization: token $GITHUB_TOKEN" \
-H "Accept: application/vnd.github.v3+json" \
https://api.github.com/repos/demkine776-sketch/mark-agent-core/actions/workflows/agent_worker.yml/dispatches \
-d '{"ref":"main"}'
