import os
from fastapi.testclient import TestClient
from app.main import app
from app.db import SessionLocal
from app.models.threat_feed import ThreatFeedEntry

def run_tests():
    print("\n--- 2. VERIFY aiOnlyDetection FLAG ---")
    
    with TestClient(app) as client:
        # 1. Login to get token
        login_response = client.post("/auth/login", json={"email": "admin@sentradns.com", "password": "admin"})
        if login_response.status_code != 200:
            print("LOGIN FAILED:", login_response.text)
            return
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Test lookup with a suspicious domain not in the feed
        test_domain = "paypal-resolution-center-auth-12345.xyz"
        print(f"Testing domain: {test_domain}")
    
        # Verify it's not in threat feed
        db = SessionLocal()
        threat = db.query(ThreatFeedEntry).filter(ThreatFeedEntry.domain == test_domain).first()
        print(f"In Threat Feed? {'Yes' if threat else 'No'}")
        db.close()
        
        lookup_response = client.post("/lookup", json={"domain": test_domain}, headers=headers)
        print("Response Code:", lookup_response.status_code)
        print("Response JSON:\n", lookup_response.json())
        
        print("\n--- 3. BACKEND ENDPOINT VERIFICATION ---")
        
        # Test /queries/recent
        queries_resp = client.get("/queries/recent", headers=headers)
        print("GET /queries/recent status:", queries_resp.status_code)
        
        # Test /analytics/summary
        analytics_resp = client.get("/analytics/summary", headers=headers)
        print("GET /analytics/summary status:", analytics_resp.status_code)
        
        # Test /lists/blocklist
        lists_resp = client.get("/lists/blocklist", headers=headers)
        print("GET /lists/blocklist status:", lists_resp.status_code)
        
        # Test POST /lists
        add_list_resp = client.post("/lists", json={"domain": "test-block.com", "listType": "blocklist", "reason": "test"}, headers=headers)
        print("POST /lists status:", add_list_resp.status_code)
        
        if add_list_resp.status_code == 200:
            list_id = add_list_resp.json()["id"]
            # Test DELETE /lists/{id}
            del_resp = client.delete(f"/lists/{list_id}", headers=headers)
            print(f"DELETE /lists/{list_id} status:", del_resp.status_code)
            
        # Test /settings (GET)
        settings_resp = client.get("/settings", headers=headers)
        print("GET /settings status:", settings_resp.status_code)
        
        # Test /settings (PATCH)
        settings_patch_resp = client.patch("/settings", json={"mlThreshold": 88}, headers=headers)
        print("PATCH /settings status:", settings_patch_resp.status_code)
    
    print("\n--- 4. SECURITY CHECK ---")
    git_ignore_backend = os.path.join(os.path.dirname(__file__), ".gitignore")
    git_ignore_frontend = os.path.join(os.path.dirname(__file__), "..", "frontend", ".gitignore")
    
    with open(git_ignore_backend, "r") as f:
        print("Backend .gitignore contains .env:", ".env" in f.read())
        
    with open(git_ignore_frontend, "r") as f:
        print("Frontend .gitignore contains .env:", ".env" in f.read())
        
    print("\n--- 5. ADMIN PASSWORD ---")
    from dotenv import load_dotenv
    load_dotenv()
    admin_pw = os.getenv("ADMIN_PASSWORD", "NOT SET")
    print(f"ADMIN_PASSWORD from env: {admin_pw}")

if __name__ == "__main__":
    run_tests()
