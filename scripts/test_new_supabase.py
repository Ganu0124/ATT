import httpx
import json

url = "https://yhiiteyspeigttsbopbi.supabase.co"
publishable_key = "sb_publishable_ypR7jEvkT-9lyWYnxx_Xug_U3Ao5daL"

def test_supabase_project():
    print(f"Target URL: {url}")
    print(f"Key prefix: {publishable_key[:16]}... len={len(publishable_key)}")
    
    headers = {
        "apikey": publishable_key,
        "Authorization": f"Bearer {publishable_key}"
    }
    
    try:
        with httpx.Client(timeout=10.0) as client:
            # 1. Test Auth Settings / Health
            print("\n1. Testing Auth Settings endpoint (/auth/v1/settings):")
            r_auth = client.get(f"{url}/auth/v1/settings", headers=headers)
            print(f"Status: {r_auth.status_code}")
            print(f"Headers: {dict(r_auth.headers)}")
            print(f"Response: {r_auth.text[:300]}")
            
            # 2. Test OpenAPI spec on REST root (/rest/v1/)
            print("\n2. Testing REST root schema (/rest/v1/):")
            r_rest = client.get(f"{url}/rest/v1/", headers=headers)
            print(f"Status: {r_rest.status_code}")
            print(f"Response preview: {r_rest.text[:300]}")
            
            # 3. Test a sample table (/rest/v1/departments)
            print("\n3. Testing table /rest/v1/departments:")
            r_dept = client.get(f"{url}/rest/v1/departments?limit=1", headers=headers)
            print(f"Status: {r_dept.status_code}")
            print(f"Response: {r_dept.text[:300]}")
            
    except Exception as e:
        print(f"Error connecting: {type(e).__name__}: {e}")

if __name__ == '__main__':
    test_supabase_project()
