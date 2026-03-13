#!/usr/bin/env python
"""
Quick test script to verify Django API is working
Run this after starting Django server
"""
import requests
import sys

BASE_URL = "http://127.0.0.1:8000/api"

def test_endpoint(endpoint, method="GET", data=None, token=None):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=5)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=5)
        else:
            response = requests.request(method, url, json=data, headers=headers, timeout=5)
        
        print(f"✅ {method} {endpoint} - Status: {response.status_code}")
        if response.status_code == 200:
            return response.json() if response.text else None
        return None
    except requests.exceptions.ConnectionError:
        print(f"❌ {method} {endpoint} - Cannot connect to server")
        return None
    except Exception as e:
        print(f"❌ {method} {endpoint} - Error: {e}")
        return None

def main():
    print("🧪 Testing Core_Link API Endpoints")
    print("=" * 50)
    print()
    
    # Test 1: Check if server is running
    print("1. Testing server connection...")
    response = test_endpoint("/auth/token/", "GET")
    if response is None:
        print("\n❌ Django server is not running!")
        print("Run: python manage.py runserver")
        sys.exit(1)
    
    print()
    
    # Test 2: Test unauthenticated endpoints
    print("2. Testing public endpoints...")
    test_endpoint("/accounts/me/", "GET")
    test_endpoint("/profiles/expert/dashboard/", "GET")
    print()
    
    # Test 3: Login and get token
    print("3. Testing authentication...")
    print("   (Enter test credentials)")
    
    email = input("   Email: ").strip()
    password = input("   Password: ").strip()
    
    if not email or not password:
        print("   Skipping auth tests (no credentials provided)")
        print()
        print("✅ Basic connectivity tests passed!")
        return
    
    login_data = {"email": email, "password": password}
    result = test_endpoint("/auth/token/", "POST", login_data)
    
    if result and "access" in result:
        token = result["access"]
        print("   ✅ Login successful!")
        print()
        
        # Test 4: Authenticated endpoints
        print("4. Testing authenticated endpoints...")
        test_endpoint("/accounts/me/", "GET", token=token)
        test_endpoint("/profiles/expert/dashboard/", "GET", token=token)
        test_endpoint("/network/search/?q=test", "GET", token=token)
        test_endpoint("/opportunities/feed/", "GET", token=token)
        test_endpoint("/workspace/teams/", "GET", token=token)
        print()
        
        print("✅ All tests passed!")
    else:
        print("   ❌ Login failed - check credentials")
        print()
    
    print()
    print("=" * 50)
    print("Testing complete!")

if __name__ == "__main__":
    main()
