"""Quick diagnostics: test Ollama, auth key existence, and a live chat request."""
import asyncio
import httpx

async def test_ollama():
    try:
        r = await httpx.AsyncClient(timeout=5).get("http://localhost:11434/api/tags")
        print(f"[Ollama] status={r.status_code}")
        if r.status_code == 200:
            data = r.json()
            models = [m["name"] for m in data.get("models", [])]
            print(f"[Ollama] available models: {models}")
        return r.status_code == 200
    except Exception as e:
        print(f"[Ollama] UNREACHABLE: {e}")
        return False

async def test_backend_health():
    try:
        r = await httpx.AsyncClient(timeout=5).get("http://127.0.0.1:8000/api/v1/health")
        print(f"[Backend /health] status={r.status_code} body={r.text[:200]}")
        return r.status_code == 200
    except Exception as e:
        print(f"[Backend /health] UNREACHABLE: {e}")
        return False

def test_api_keys():
    from backend.auth.manager import AuthManager
    from backend.db.database import Database
    db = Database()
    am = AuthManager(db=db)
    owner = am.get_owner()
    print(f"[Auth] owner={owner}")
    keys = am.list_keys(owner["user_id"])
    print(f"[Auth] existing keys ({len(keys)}):")
    for k in keys:
        print(f"  key_id={k['key_id']} name={k.get('name')} scopes={k.get('scopes')} revoked={k.get('revoked')}")
    return owner, keys

async def main():
    print("=== N.O.I.R. Diagnostics ===")
    ollama_ok = await test_ollama()
    backend_ok = await test_backend_health()
    owner, keys = test_api_keys()
    
    print("\n--- Summary ---")
    print(f"Ollama running: {ollama_ok}")
    print(f"Backend running: {backend_ok}")
    print(f"API keys in DB: {len(keys)}")

asyncio.run(main())
