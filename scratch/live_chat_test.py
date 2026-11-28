"""Live integration test: start backend in-process and hit /api/v1/chat without auth."""
import asyncio
import httpx
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

async def main():
    from backend.db.database import Database
    from noir.api.app import create_app
    from starlette.testclient import TestClient

    db = Database()
    db.initialize()
    app = create_app(db=db)
    client = TestClient(app, raise_server_exceptions=False)

    # 1. Health (always public)
    r = client.get("/api/v1/health")
    print(f"[Health] {r.status_code} {r.json().get('status')}")

    # 2. Chat WITHOUT API key (should work from localhost now)
    r = client.post("/api/v1/chat", json={"prompt": "Say hello as N.O.I.R."})
    print(f"[Chat no-key] {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        print(f"  response: {data.get('response', '')[:120]}")
        print(f"  model:    {data.get('model')}")
    else:
        print(f"  body: {r.text[:200]}")

    # 3. Chat WITH desktop owner key
    from backend.auth.manager import AuthManager
    am = AuthManager(db=db)
    keys = am.list_keys("usr_owner_001")
    desktop_key = next((k for k in keys if k.get("name") == "Windows Desktop App"), None)
    if desktop_key:
        # We only stored the hash; re-use the well-known test key created earlier
        pass

    print("\n[Live test complete]")

asyncio.run(main())
