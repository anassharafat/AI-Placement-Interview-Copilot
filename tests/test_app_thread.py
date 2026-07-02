import sys
import os
import threading
import time
import requests

# Add parent directory to path so we can import local modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server import start_mcp_server

print("Booting diagnostic thread on port 8000...")
thread = threading.Thread(target=start_mcp_server, kwargs={"port": 8000}, daemon=True)
thread.start()

# Give it a moment to boot
time.sleep(3)

try:
    print("Checking HTTP endpoint http://localhost:8000/tools ...")
    r = requests.get("http://localhost:8000/tools", timeout=5)
    print(f"Status Code: {r.status_code}")
    print(f"Response: {r.json()}")
except Exception as e:
    print(f"Failed to query endpoint: {e}")

print("Test complete.")
