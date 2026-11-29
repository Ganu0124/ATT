import httpx
import json

url = "https://yhiiteyspeigttsbopbi.supabase.co"
key = "sb_publishable_ypR7jEvkT-9lyWYnxx_Xug_U3Ao5daL"

def test_auth():
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    
    with httpx.Client(timeout=10.0) as client:
        # Check settings
        r_settings = client.get(f"{url}/auth/v1/settings", headers=headers)
        print("Auth Settings status:", r_settings.status_code)
        print("Auth Settings payload:", json.dumps(r_settings.json(), indent=2)[:400])
        
        # Test anonymous auth / signup with dummy test account
        payload = {
            "email": "test_verification_probe_att20@amrita.edu",
            "password": "TemporaryProbePassword123!@#"
        }
        r_signup = client.post(f"{url}/auth/v1/signup", headers=headers, json=payload)
        print("\nAuth Signup probe status:", r_signup.status_code)
        print("Auth Signup response:", r_signup.text[:300])

if __name__ == '__main__':
    test_auth()
