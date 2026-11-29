import httpx

url = "https://yhiiteyspeigttsbopbi.supabase.co"
key = "sb_publishable_ypR7jEvkT-9lyWYnxx_Xug_U3Ao5daL"

def test_variations():
    tests = [
        ("No headers", {}),
        ("apikey header only", {"apikey": key}),
        ("Authorization header only", {"Authorization": f"Bearer {key}"}),
        ("Both headers", {"apikey": key, "Authorization": f"Bearer {key}"}),
        ("x-api-key header", {"x-api-key": key}),
    ]
    
    with httpx.Client(timeout=10.0) as client:
        # Check root /
        print("=== PROBING ROOT (/) ===")
        for name, headers in tests:
            try:
                r = client.get(f"{url}/", headers=headers)
                print(f"{name}: {r.status_code} - {r.text[:100]}")
            except Exception as e:
                print(f"{name}: {e}")
                
        # Check /auth/v1/health
        print("\n=== PROBING /auth/v1/health ===")
        for name, headers in tests:
            try:
                r = client.get(f"{url}/auth/v1/health", headers=headers)
                print(f"{name}: {r.status_code} - {r.text[:100]}")
            except Exception as e:
                print(f"{name}: {e}")

        # Check /rest/v1/
        print("\n=== PROBING /rest/v1/ ===")
        for name, headers in tests:
            try:
                r = client.get(f"{url}/rest/v1/", headers=headers)
                print(f"{name}: {r.status_code} - {r.text[:100]}")
            except Exception as e:
                print(f"{name}: {e}")
                
        # Check response server/headers
        print("\n=== DETAILED HEADERS FROM 403 RESPONSE ===")
        r = client.get(f"{url}/rest/v1/", headers={"apikey": key})
        for k, v in r.headers.items():
            print(f"  {k}: {v}")
        print(f"Body: {r.text}")

if __name__ == '__main__':
    test_variations()
