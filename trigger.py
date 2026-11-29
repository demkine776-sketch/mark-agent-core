import os
import urllib.request
import json

def trigger():
    token = os.environ.get("GITHUB_TOKEN")
    url = "https://api.github.com/repos/demkine776-sketch/mark-agent-core/actions/workflows/agent_worker.yml/dispatches"
    data = json.dumps({"ref": "main"}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "Content-Type": "application/json"
    })
    urllib.request.urlopen(req)

if __name__ == "__main__":
    trigger()
