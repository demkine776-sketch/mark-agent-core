import requests
import base64
import ast
import time
import os

def safe_update_file(repo, path, content, commit_message, token):
    if path.endswith('.py'):
        try:
            ast.parse(content)
        except SyntaxError as e:
            return f"Syntax error in {path}: {e}"
    
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
    url = f"https://api.github.com/repos/{repo}/contents/{path}"
    
    # Get current SHA
    response = requests.get(url, headers=headers)
    sha = response.json().get('sha') if response.status_code == 200 else None
    
    # Prepare data
    data = {
        "message": commit_message,
        "content": base64.b64encode(content.encode()).decode(),
        "branch": "main"
    }
    if sha:
        data["sha"] = sha
        
    # Put file
    put_res = requests.put(url, headers=headers, json=data)
    time.sleep(2)
    return put_res.json() if put_res.status_code in [200, 201] else put_res.text

def check_latest_workflow_status(repo, token):
    url = f"https://api.github.com/repos/{repo}/actions/runs?per_page=1"
    headers = {"Authorization": f"token {token}"}
    return requests.get(url, headers=headers).json()
