#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for SignalForge AI News Engine
Tests all critical endpoints and functionality for Turkish news automation platform
"""

import requests
import sys
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class SignalForgeAPITester:
    def __init__(self, base_url: str = "https://editorial-flux.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.user_id = None
        self.workspace_id = None
        self.source_id = None
        self.brand_id = None
        self.account_id = None
        
        # Test data for Turkish news platform
        timestamp = datetime.now().strftime('%H%M%S')
        self.test_user = {
            "email": f"test{timestamp}@signalforge.com",
            "password": "Test123456",
            "name": "Test User",
            "workspace_name": "Test Workspace"
        }

    def log_test(self, name: str, success: bool, message: str = "", response_data: Any = None):
        """Log test results"""
        self.tests_run += 1
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"\n{status} - {name}")
        
        if success:
            self.tests_passed += 1
            if message:
                print(f"    {message}")
        else:
            self.failed_tests.append({"test": name, "message": message})
            print(f"    ERROR: {message}")
            if response_data:
                print(f"    Response: {json.dumps(response_data, indent=2, ensure_ascii=False)}")

    def make_request(self, method: str, endpoint: str, data: Dict = None, 
                    expected_status: int = 200, params: Dict = None) -> tuple:
        """Make HTTP request with proper headers"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        # Add auth token if available
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=30)
            else:
                return False, {"error": f"Unsupported method: {method}"}

            success = response.status_code == expected_status
            try:
                response_data = response.json()
            except:
                response_data = {"status_code": response.status_code, "text": response.text}
            
            return success, response_data

        except Exception as e:
            return False, {"error": str(e)}

    def test_health_check(self):
        """Test health endpoint"""
        success, response = self.make_request('GET', 'health')
        
        if success and response.get('status') == 'healthy':
            self.log_test("Health Check", True, "Service is healthy")
            return True
        else:
            self.log_test("Health Check", False, "Health check failed", response)
            return False

    def test_user_registration(self):
        """Test user registration"""
        success, response = self.make_request('POST', 'auth/register', self.test_user)
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.log_test("User Registration", True, "User registered successfully")
            return True
        else:
            self.log_test("User Registration", False, "Failed to register user", response)
            return False

    def test_user_login(self):
        """Test user login"""
        login_data = {
            "email": self.test_user["email"],
            "password": self.test_user["password"]
        }
        
        success, response = self.make_request('POST', 'auth/login', login_data)
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.log_test("User Login", True, "Login successful")
            return True
        else:
            self.log_test("User Login", False, "Login failed", response)
            return False

    def test_auth_me(self):
        """Test /auth/me endpoint"""
        success, response = self.make_request('GET', 'auth/me')
        
        if success and 'id' in response:
            self.user_id = response['id']
            user_email = response.get('email')
            self.log_test("Auth Me", True, f"Retrieved user info: {user_email}")
            return True
        else:
            self.log_test("Auth Me", False, "Failed to get user info", response)
            return False

    def test_get_workspaces(self):
        """Test getting workspaces"""
        success, response = self.make_request('GET', 'auth/workspaces')
        
        if success and isinstance(response, list) and len(response) > 0:
            self.workspace_id = response[0]['id']
            workspace_name = response[0].get('name', 'Unknown')
            self.log_test("Get Workspaces", True, f"Retrieved {len(response)} workspaces, using: {workspace_name}")
            return True
        else:
            self.log_test("Get Workspaces", False, "Failed to get workspaces or no workspaces found", response)
            return False

    def test_create_source(self):
        """Test creating a Google News source"""
        if not self.workspace_id:
            self.log_test("Create Source", False, "No workspace_id available")
            return False
        
        source_data = {
            "workspace_id": self.workspace_id,
            "name": "Türkiye Haberleri",
            "source_type": "google_news",
            "url": "https://news.google.com/rss",
            "language": "tr",
            "region": "TR",
            "keywords": ["teknoloji", "yapay zeka"]
        }
        
        success, response = self.make_request('POST', 'sources', source_data)
        
        if success and 'id' in response:
            self.source_id = response['id']
            self.log_test("Create Source", True, f"Source created with ID: {self.source_id}")
            return True
        else:
            self.log_test("Create Source", False, "Failed to create source", response)
            return False

    def test_list_sources(self):
        """Test listing sources for workspace"""
        if not self.workspace_id:
            self.log_test("List Sources", False, "No workspace_id available")
            return False
        
        params = {"workspace_id": self.workspace_id}
        success, response = self.make_request('GET', 'sources', params=params)
        
        if success and isinstance(response, list):
            source_count = len(response)
            self.log_test("List Sources", True, f"Retrieved {source_count} sources")
            return True
        else:
            self.log_test("List Sources", False, "Failed to list sources", response)
            return False

    def test_create_brand(self):
        """Test creating a brand"""
        if not self.workspace_id:
            self.log_test("Create Brand", False, "No workspace_id available")
            return False
        
        brand_data = {
            "workspace_id": self.workspace_id,
            "name": "Test Haber Markası",
            "niche": "teknoloji",
            "target_audience": "Türkiye'deki teknoloji meraklıları"
        }
        
        success, response = self.make_request('POST', 'brands', brand_data)
        
        if success and 'id' in response:
            self.brand_id = response['id']
            self.log_test("Create Brand", True, f"Brand created with ID: {self.brand_id}")
            return True
        else:
            self.log_test("Create Brand", False, "Failed to create brand", response)
            return False

    def test_create_account(self):
        """Test creating an X account for the brand"""
        if not self.brand_id:
            self.log_test("Create Account", False, "No brand_id available")
            return False
        
        account_data = {
            "brand_id": self.brand_id,
            "platform": "x",
            "account_name": "Test Haber TR",
            "account_username": "test_haber_tr",
            "niche": "teknoloji",
            "target_audience": "Türkiye'deki teknoloji meraklıları"
        }
        
        success, response = self.make_request('POST', f'brands/{self.brand_id}/accounts', account_data)
        
        if success and 'id' in response:
            self.account_id = response['id']
            self.log_test("Create Account", True, f"Account created with ID: {self.account_id}")
            return True
        else:
            self.log_test("Create Account", False, "Failed to create account", response)
            return False

    def test_mock_connect_account(self):
        """Test mock connecting the account"""
        if not self.account_id:
            self.log_test("Mock Connect Account", False, "No account_id available")
            return False
        
        success, response = self.make_request('POST', f'brands/accounts/{self.account_id}/mock-connect')
        
        if success:
            self.log_test("Mock Connect Account", True, "Account mock connected successfully")
            return True
        else:
            self.log_test("Mock Connect Account", False, "Failed to mock connect account", response)
            return False

    def test_run_ingestion(self):
        """Test running ingestion cycle"""
        if not self.workspace_id:
            self.log_test("Run Ingestion", False, "No workspace_id available")
            return False
        
        params = {"workspace_id": self.workspace_id}
        success, response = self.make_request('POST', 'sources/run-ingestion', params=params)
        
        if success:
            items_count = response.get('items_ingested', 0)
            self.log_test("Run Ingestion", True, f"Ingestion completed, {items_count} items processed")
            return True
        else:
            self.log_test("Run Ingestion", False, "Failed to run ingestion", response)
            return False

    def test_run_clustering(self):
        """Test running clustering on ingested items"""
        if not self.workspace_id:
            self.log_test("Run Clustering", False, "No workspace_id available")
            return False
        
        params = {"workspace_id": self.workspace_id}
        success, response = self.make_request('POST', 'stories/run-clustering', params=params)
        
        if success:
            clusters_count = response.get('clusters_created', 0)
            self.log_test("Run Clustering", True, f"Clustering completed, {clusters_count} clusters created")
            return True
        else:
            self.log_test("Run Clustering", False, "Failed to run clustering", response)
            return False

    def test_get_clusters(self):
        """Test getting story clusters"""
        if not self.workspace_id:
            self.log_test("Get Clusters", False, "No workspace_id available")
            return False
        
        params = {"workspace_id": self.workspace_id}
        success, response = self.make_request('GET', 'stories/clusters', params=params)
        
        if success and isinstance(response, list):
            cluster_count = len(response)
            self.log_test("Get Clusters", True, f"Retrieved {cluster_count} clusters")
            return True
        else:
            self.log_test("Get Clusters", False, "Failed to get clusters", response)
            return False

    def test_analytics_dashboard(self):
        """Test analytics dashboard endpoint"""
        if not self.workspace_id:
            self.log_test("Analytics Dashboard", False, "No workspace_id available")
            return False
        
        params = {"workspace_id": self.workspace_id}
        success, response = self.make_request('GET', 'analytics/dashboard', params=params)
        
        if success and isinstance(response, dict):
            self.log_test("Analytics Dashboard", True, "Retrieved dashboard analytics")
            return True
        else:
            self.log_test("Analytics Dashboard", False, "Failed to get analytics", response)
            return False

    def run_all_tests(self):
        """Run comprehensive test suite for SignalForge"""
        print("🚀 Starting SignalForge AI News Engine API Tests")
        print("=" * 60)
        
        # Health Check
        print("\n📋 HEALTH CHECK")
        if not self.test_health_check():
            print("⚠️  Service is not healthy, continuing with tests...")
        
        # Authentication Tests
        print("\n📋 AUTHENTICATION TESTS")
        if not self.test_user_registration():
            return self.print_summary()
        
        if not self.test_user_login():
            return self.print_summary()
        
        if not self.test_auth_me():
            return self.print_summary()
        
        # Workspace Tests
        print("\n📋 WORKSPACE TESTS")
        if not self.test_get_workspaces():
            return self.print_summary()
        
        # Source Management Tests
        print("\n📋 SOURCE MANAGEMENT TESTS")
        self.test_create_source()
        self.test_list_sources()
        
        # Brand & Account Tests
        print("\n📋 BRAND & ACCOUNT TESTS")
        self.test_create_brand()
        self.test_create_account()
        self.test_mock_connect_account()
        
        # Content Pipeline Tests
        print("\n📋 CONTENT PIPELINE TESTS")
        self.test_run_ingestion()
        self.test_run_clustering()
        self.test_get_clusters()
        
        # Analytics Tests
        print("\n📋 ANALYTICS TESTS")
        self.test_analytics_dashboard()
        
        return self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 SIGNALFORGE TEST SUMMARY")
        print("=" * 60)
        
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {len(self.failed_tests)}")
        print(f"Success Rate: {success_rate:.1f}%")
        
        if self.failed_tests:
            print("\n❌ FAILED TESTS:")
            for i, test in enumerate(self.failed_tests, 1):
                print(f"{i}. {test['test']}: {test['message']}")
        
        print("\n" + "=" * 60)
        
        return 0 if success_rate >= 70 else 1

def main():
    """Main test execution"""
    tester = SignalForgeAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())