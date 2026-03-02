import sys
import os
import asyncio
import traceback

print("Starting verification script...", flush=True)

# Ensure project root is in path
project_root = os.path.abspath(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.append(project_root)

# Import the agent package (this triggers vertexai.init via __init__.py)
import rag_agent 
from rag_agent.tools.list_corpora import list_corpora

def verify_auth():
    print("Verifying Service Account Authentication...", flush=True)
    
    # Check env vars
    print(f"GOOGLE_APPLICATION_CREDENTIALS: {os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')}", flush=True)
    print(f"GOOGLE_CLOUD_PROJECT: {os.environ.get('GOOGLE_CLOUD_PROJECT')}", flush=True)

    try:
        # Call list_corpora tool directly
        print("Calling list_corpora tool...", flush=True)
        result = list_corpora()
        
        if result and result.get("status") == "success":
             print("SUCCESS: Authentication verified! Corpora list retrieved.", flush=True)
             corpora = result.get("corpora", [])
             print(f"Found {len(corpora)} corpora.", flush=True)
             for c in corpora:
                 print(f" - {c['display_name']} ({c['resource_name']})", flush=True)
        else:
             print(f"WARNING: list_corpora returned unexpected result: {result}", flush=True)

    except Exception as e:
        print(f"ERROR: Verification failed with exception: {e}", flush=True)
        traceback.print_exc()

if __name__ == "__main__":
    verify_auth()
