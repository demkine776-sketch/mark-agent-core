import os
import requests

repo = "demkine776-sketch/mark-agent-core"
workflow_id = "agent_worker.yml"
token = os.environ.get("GITHUB_TOKEN")

url = f"https://api.github.com/repos/{repo}/actions/workflows/{workflow_id}/dispatches"
headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}
data = {"ref": "main"}

response = requests.post(url, headers=headers, json=data)
print(f"Status: {response.status_code}")
