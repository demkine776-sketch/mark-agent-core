import os
import subprocess

token = os.environ.get("GITHUB_TOKEN")
repo = "demkine776-sketch/mark-agent-core"
workflow_id = "agent_worker.yml"

cmd = [
    "curl", "-L",
    "-X", "POST",
    "-H", f"Authorization: Bearer {token}",
    "-H", "Accept: application/vnd.github+json",
    f"https://api.github.com/repos/{repo}/actions/workflows/{workflow_id}/dispatches",
    "-d", '{"ref":"main"}'
]
subprocess.run(cmd)
