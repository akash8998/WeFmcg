#!/usr/bin/env python3
"""
Backend API Testing Script for User Management System
Tests all user management endpoints and authentication
"""

import requests
import json
import sys
import os
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://wefmcg-supply.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.admin_token = None
        self.regular_user_token = None
        self.admin_user_id = None
        self.regular_user_id = None
        self.test_results = []
        
    def log_test(self, test_name, success, message, details=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name} - {message}")
        if details and not success:
            print(f"   Details: {details}")
    
    def test_health_check(self):
        """Test basic API health"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("Health Check", True, "API is healthy and database connected")
                    return True
                else:
                    self.log_test("Health Check", False, f"API unhealthy: {data}")
                    return False
            else:
                self.log_test("Health Check", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("Health Check", False, f"Connection error: {str(e)}")
            return False
    
    def test_root_endpoint(self):
        """Test root API endpoint"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "Supply Chain Management System API" in data.get("message", ""):
                    self.log_test("Root Endpoint", True, "Root endpoint responding correctly")
                    return True
                else:
                    self.log_test("Root Endpoint", False, f"Unexpected response: {data}")
                    return False
            else:
                self.log_test("Root Endpoint", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("Root Endpoint", False, f"Connection error: {str(e)}")
            return False
    
    def create_test_admin(self):
        """Create a test admin user"""
        admin_data = {
            "username": "testadmin_" + str(int(datetime.now().timestamp())),
            "email": f"admin_{int(datetime.now().timestamp())}@wefmcg.com",
            "password": "AdminPass123!",
            "role": "admin",
            "full_name": "Test Administrator",
            "phone": "+91-9876543210",
            "city": "Mumbai",
            "state": "Maharashtra"
        }
        
        try:
            response = requests.post(f"{self.base_url}/auth/register", 
                                   json=admin_data, timeout=10)
            if response.status_code == 201:
                user_data = response.json()
                self.admin_user_id = user_data["id"]
                self.log_test("Admin Registration", True, f"Admin user created: {admin_data['username']}")
                return admin_data
            else:
                self.log_test("Admin Registration", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return None
        except requests.exceptions.RequestException as e:
            self.log_test("Admin Registration", False, f"Connection error: {str(e)}")
            return None
    
    def create_test_user(self):
        """Create a test regular user"""
        user_data = {
            "username": "testuser_" + str(int(datetime.now().timestamp())),
            "email": f"user_{int(datetime.now().timestamp())}@wefmcg.com",
            "password": "UserPass123!",
            "role": "employee",
            "full_name": "Test Employee",
            "phone": "+91-9876543211",
            "city": "Delhi",
            "state": "Delhi",
            "company_name": "Test Company Ltd"
        }
        
        try:
            response = requests.post(f"{self.base_url}/auth/register", 
                                   json=user_data, timeout=10)
            if response.status_code == 201:
                user_response = response.json()
                self.regular_user_id = user_response["id"]
                self.log_test("User Registration", True, f"Regular user created: {user_data['username']}")
                return user_data
            else:
                self.log_test("User Registration", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return None
        except requests.exceptions.RequestException as e:
            self.log_test("User Registration", False, f"Connection error: {str(e)}")
            return None
    
    def login_user(self, username, password, user_type="user"):
        """Login and get JWT token"""
        login_data = {
            "username": username,
            "password": password
        }
        
        try:
            response = requests.post(f"{self.base_url}/auth/login", 
                                   json=login_data, timeout=10)
            if response.status_code == 200:
                data = response.json()
                token = data["access_token"]
                if user_type == "admin":
                    self.admin_token = token
                else:
                    self.regular_user_token = token
                self.log_test(f"{user_type.title()} Login", True, f"Successfully logged in {username}")
                return token
            else:
                self.log_test(f"{user_type.title()} Login", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return None
        except requests.exceptions.RequestException as e:
            self.log_test(f"{user_type.title()} Login", False, f"Connection error: {str(e)}")
            return None
    
    def test_get_users_endpoint(self):
        """Test GET /api/users endpoint (Admin only)"""
        if not self.admin_token:
            self.log_test("GET /users", False, "No admin token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        
        try:
            response = requests.get(f"{self.base_url}/users/", 
                                  headers=headers, timeout=30)
            if response.status_code == 200:
                users = response.json()
                if isinstance(users, list):
                    self.log_test("GET /users", True, f"Retrieved {len(users)} users successfully")
                    return True
                else:
                    self.log_test("GET /users", False, f"Expected list, got: {type(users)}")
                    return False
            elif response.status_code == 403:
                self.log_test("GET /users", False, "Access forbidden - check admin role")
                return False
            else:
                self.log_test("GET /users", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.Timeout:
            self.log_test("GET /users", False, "Request timeout - endpoint may be hanging")
            return False
        except requests.exceptions.RequestException as e:
            self.log_test("GET /users", False, f"Connection error: {str(e)}")
            return False
    
    def test_search_users_endpoint(self):
        """Test GET /api/users/search endpoint"""
        if not self.admin_token:
            self.log_test("GET /users/search", False, "No admin token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        params = {"q": "test", "limit": 10}
        
        try:
            response = requests.get(f"{self.base_url}/users/search", 
                                  headers=headers, params=params, timeout=15)
            if response.status_code == 200:
                users = response.json()
                if isinstance(users, list):
                    self.log_test("GET /users/search", True, f"Search returned {len(users)} users")
                    return True
                else:
                    self.log_test("GET /users/search", False, f"Expected list, got: {type(users)}")
                    return False
            else:
                self.log_test("GET /users/search", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("GET /users/search", False, f"Connection error: {str(e)}")
            return False
    
    def test_get_user_by_id(self):
        """Test GET /api/users/{id} endpoint"""
        if not self.admin_token or not self.regular_user_id:
            self.log_test("GET /users/{id}", False, "Missing admin token or user ID")
            return False
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        
        try:
            response = requests.get(f"{self.base_url}/users/{self.regular_user_id}", 
                                  headers=headers, timeout=10)
            if response.status_code == 200:
                user = response.json()
                if user.get("id") == self.regular_user_id:
                    self.log_test("GET /users/{id}", True, "Retrieved user by ID successfully")
                    return True
                else:
                    self.log_test("GET /users/{id}", False, f"ID mismatch: expected {self.regular_user_id}, got {user.get('id')}")
                    return False
            elif response.status_code == 404:
                self.log_test("GET /users/{id}", False, "User not found")
                return False
            else:
                self.log_test("GET /users/{id}", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("GET /users/{id}", False, f"Connection error: {str(e)}")
            return False
    
    def test_update_user_status(self):
        """Test PUT /api/users/{id}/status endpoint"""
        if not self.admin_token or not self.regular_user_id:
            self.log_test("PUT /users/{id}/status", False, "Missing admin token or user ID")
            return False
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        params = {"new_status": "active"}
        
        try:
            # Test updating status to active
            response = requests.put(f"{self.base_url}/users/{self.regular_user_id}/status", 
                                  headers=headers, params=params, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if "status updated" in result.get("message", "").lower():
                    self.log_test("PUT /users/{id}/status", True, "User status updated successfully")
                    return True
                else:
                    self.log_test("PUT /users/{id}/status", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_test("PUT /users/{id}/status", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("PUT /users/{id}/status", False, f"Connection error: {str(e)}")
            return False
    
    def test_unauthorized_access(self):
        """Test that endpoints properly reject unauthorized access"""
        try:
            # Test without token
            response = requests.get(f"{self.base_url}/users/", timeout=10)
            if response.status_code in [401, 403]:
                self.log_test("Unauthorized Access Test", True, f"Properly rejected request without token (HTTP {response.status_code})")
                return True
            else:
                self.log_test("Unauthorized Access Test", False, 
                            f"Expected 401/403, got {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("Unauthorized Access Test", False, f"Connection error: {str(e)}")
            return False
    
    def test_regular_user_access_restriction(self):
        """Test that regular users cannot access admin endpoints"""
        if not self.regular_user_token:
            self.log_test("Regular User Access Restriction", False, "No regular user token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.regular_user_token}"}
        
        try:
            response = requests.get(f"{self.base_url}/users/", 
                                  headers=headers, timeout=10)
            if response.status_code == 403:
                self.log_test("Regular User Access Restriction", True, "Properly restricted regular user access")
                return True
            else:
                self.log_test("Regular User Access Restriction", False, 
                            f"Expected 403, got {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            self.log_test("Regular User Access Restriction", False, f"Connection error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("=" * 60)
        print("BACKEND API TESTING - USER MANAGEMENT SYSTEM")
        print("=" * 60)
        print(f"Testing against: {self.base_url}")
        print()
        
        # Basic connectivity tests
        print("🔍 BASIC CONNECTIVITY TESTS")
        print("-" * 30)
        if not self.test_health_check():
            print("❌ Health check failed - stopping tests")
            return False
        
        self.test_root_endpoint()
        print()
        
        # Authentication tests
        print("🔐 AUTHENTICATION TESTS")
        print("-" * 30)
        admin_data = self.create_test_admin()
        user_data = self.create_test_user()
        
        if not admin_data or not user_data:
            print("❌ Failed to create test users - stopping tests")
            return False
        
        admin_token = self.login_user(admin_data["username"], admin_data["password"], "admin")
        user_token = self.login_user(user_data["username"], user_data["password"], "user")
        
        if not admin_token:
            print("❌ Admin login failed - stopping tests")
            return False
        print()
        
        # User Management API tests
        print("👥 USER MANAGEMENT API TESTS")
        print("-" * 30)
        self.test_get_users_endpoint()
        self.test_search_users_endpoint()
        self.test_get_user_by_id()
        self.test_update_user_status()
        print()
        
        # Security tests
        print("🔒 SECURITY TESTS")
        print("-" * 30)
        self.test_unauthorized_access()
        self.test_regular_user_access_restriction()
        print()
        
        # Summary
        self.print_summary()
        return True
    
    def print_summary(self):
        """Print test summary"""
        print("=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        failed = len(self.test_results) - passed
        
        print(f"Total Tests: {len(self.test_results)}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"Success Rate: {(passed/len(self.test_results)*100):.1f}%")
        print()
        
        if failed > 0:
            print("FAILED TESTS:")
            print("-" * 20)
            for result in self.test_results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['message']}")
        
        print()
        print("CRITICAL ISSUES FOUND:" if failed > 0 else "✅ ALL TESTS PASSED!")
        
        # Check for specific critical issues
        critical_issues = []
        for result in self.test_results:
            if not result["success"]:
                if "timeout" in result["message"].lower() or "hanging" in result["message"].lower():
                    critical_issues.append(f"API Hanging: {result['test']}")
                elif "connection error" in result["message"].lower():
                    critical_issues.append(f"Connection Issue: {result['test']}")
                elif result["test"] == "GET /users" and "403" not in result["message"]:
                    critical_issues.append("User Management API not working")
        
        if critical_issues:
            print("🚨 CRITICAL ISSUES:")
            for issue in critical_issues:
                print(f"   - {issue}")
        
        return failed == 0

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)