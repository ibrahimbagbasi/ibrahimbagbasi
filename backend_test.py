#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Salon Booking Platform
Tests all critical endpoints and functionality
"""

import requests
import sys
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class SalonAPITester:
    def __init__(self, base_url: str = "https://editorial-flux.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.user_id = None
        self.admin_user_id = None
        
        # Test data
        self.test_user = {
            "name": f"Test User {datetime.now().strftime('%H%M%S')}",
            "email": f"test{datetime.now().strftime('%H%M%S')}@salon.com",
            "password": "TestPass123!"
        }
        
        self.admin_creds = {
            "email": "admin@salon.com",
            "password": "admin123"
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
                print(f"    Response: {response_data}")

    def make_request(self, method: str, endpoint: str, data: Dict = None, 
                    expected_status: int = 200, use_admin: bool = False) -> tuple:
        """Make HTTP request with proper headers"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        # Add auth token if available
        token = self.admin_token if use_admin else self.token
        if token:
            headers['Authorization'] = f'Bearer {token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)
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

    def test_user_registration(self):
        """Test user registration"""
        success, response = self.make_request('POST', 'auth/register', self.test_user)
        
        if success and 'token' in response:
            self.token = response['token']
            self.user_id = response['user']['id']
            self.log_test("User Registration", True, f"User created with ID: {self.user_id}")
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
        
        if success and 'token' in response:
            self.token = response['token']
            self.log_test("User Login", True, "Login successful")
            return True
        else:
            self.log_test("User Login", False, "Login failed", response)
            return False

    def test_admin_login(self):
        """Test admin login"""
        success, response = self.make_request('POST', 'auth/login', self.admin_creds)
        
        if success and 'token' in response:
            self.admin_token = response['token']
            self.admin_user_id = response['user']['id']
            self.log_test("Admin Login", True, "Admin login successful")
            return True
        else:
            self.log_test("Admin Login", False, "Admin login failed", response)
            return False

    def test_get_services(self):
        """Test getting services list"""
        success, response = self.make_request('GET', 'services')
        
        if success and isinstance(response, list):
            service_count = len(response)
            self.log_test("Get Services", True, f"Retrieved {service_count} services")
            return response
        else:
            self.log_test("Get Services", False, "Failed to get services", response)
            return []

    def test_get_staff(self):
        """Test getting staff list"""
        success, response = self.make_request('GET', 'staff')
        
        if success and isinstance(response, list):
            staff_count = len(response)
            self.log_test("Get Staff", True, f"Retrieved {staff_count} staff members")
            return response
        else:
            self.log_test("Get Staff", False, "Failed to get staff", response)
            return []

    def test_get_availability(self, service_id: str, staff_id: str = None):
        """Test availability endpoint"""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        endpoint = f"availability?date={tomorrow}&serviceId={service_id}"
        if staff_id:
            endpoint += f"&staffId={staff_id}"
        
        success, response = self.make_request('GET', endpoint)
        
        if success and 'slots' in response:
            slot_count = len(response['slots'])
            self.log_test("Get Availability", True, f"Retrieved {slot_count} available slots")
            return response['slots']
        else:
            self.log_test("Get Availability", False, "Failed to get availability", response)
            return []

    def test_coupon_validation(self):
        """Test coupon validation"""
        coupon_data = {
            "code": "WELCOME10",
            "serviceId": "test-service-id",
            "amount": 100.0
        }
        
        success, response = self.make_request('POST', 'coupons/validate', coupon_data)
        
        if success:
            is_valid = response.get('valid', False)
            discount = response.get('discountAmount', 0)
            self.log_test("Coupon Validation", True, f"Coupon valid: {is_valid}, Discount: ${discount}")
            return response
        else:
            self.log_test("Coupon Validation", False, "Coupon validation failed", response)
            return {}

    def test_create_appointment(self, service_id: str, staff_id: str, slots: list):
        """Test appointment creation"""
        if not slots:
            self.log_test("Create Appointment", False, "No available slots to test")
            return None
        
        # Use tomorrow's date with first available slot
        tomorrow = datetime.now() + timedelta(days=1)
        slot_time = slots[0]  # Use first available slot
        hour, minute = map(int, slot_time.split(':'))
        appointment_time = tomorrow.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        appointment_data = {
            "serviceId": service_id,
            "staffId": staff_id,
            "startDateTime": appointment_time.isoformat(),
            "noteCustomer": "Test appointment",
            "couponCode": "WELCOME10",
            "loyaltyPointsUsed": 0
        }
        
        success, response = self.make_request('POST', 'appointments', appointment_data, 200)
        
        if success and response.get('success'):
            appointment_id = response.get('appointmentId')
            self.log_test("Create Appointment", True, f"Appointment created: {appointment_id}")
            return appointment_id
        else:
            self.log_test("Create Appointment", False, "Failed to create appointment", response)
            return None

    def test_get_my_appointments(self):
        """Test getting user's appointments"""
        success, response = self.make_request('GET', 'appointments/my')
        
        if success and isinstance(response, list):
            appointment_count = len(response)
            self.log_test("Get My Appointments", True, f"Retrieved {appointment_count} appointments")
            return response
        else:
            self.log_test("Get My Appointments", False, "Failed to get appointments", response)
            return []

    def test_admin_get_appointments(self):
        """Test admin getting all appointments"""
        success, response = self.make_request('GET', 'admin/appointments', use_admin=True)
        
        if success and isinstance(response, list):
            appointment_count = len(response)
            self.log_test("Admin Get Appointments", True, f"Admin retrieved {appointment_count} appointments")
            return response
        else:
            self.log_test("Admin Get Appointments", False, "Admin failed to get appointments", response)
            return []

    def test_admin_approve_appointment(self, appointment_id: str):
        """Test admin approving appointment"""
        if not appointment_id:
            self.log_test("Admin Approve Appointment", False, "No appointment ID provided")
            return False
        
        approve_data = {"noteAdmin": "Approved by admin"}
        success, response = self.make_request('PATCH', f'admin/appointments/{appointment_id}/approve', 
                                            approve_data, use_admin=True)
        
        if success and response.get('success'):
            self.log_test("Admin Approve Appointment", True, "Appointment approved successfully")
            return True
        else:
            self.log_test("Admin Approve Appointment", False, "Failed to approve appointment", response)
            return False

    def test_loyalty_balance(self):
        """Test getting loyalty balance"""
        success, response = self.make_request('GET', 'me/loyalty')
        
        if success and 'balance' in response:
            balance = response['balance']
            transaction_count = len(response.get('transactions', []))
            self.log_test("Get Loyalty Balance", True, f"Balance: {balance} points, {transaction_count} transactions")
            return response
        else:
            self.log_test("Get Loyalty Balance", False, "Failed to get loyalty balance", response)
            return {}

    def test_notification_preferences(self):
        """Test notification preferences"""
        # Get current preferences
        success, response = self.make_request('GET', 'me/notification-preferences')
        
        if success:
            self.log_test("Get Notification Preferences", True, "Retrieved preferences")
            
            # Update preferences
            update_data = {
                "emailEnabled": True,
                "smsEnabled": False,
                "whatsappEnabled": False
            }
            
            success, response = self.make_request('PATCH', 'me/notification-preferences', update_data)
            
            if success and response.get('success'):
                self.log_test("Update Notification Preferences", True, "Preferences updated")
                return True
            else:
                self.log_test("Update Notification Preferences", False, "Failed to update preferences", response)
                return False
        else:
            self.log_test("Get Notification Preferences", False, "Failed to get preferences", response)
            return False

    def test_calendar_token(self):
        """Test calendar ICS token generation"""
        success, response = self.make_request('GET', 'calendar/ics/token')
        
        if success and 'token' in response:
            token = response['token']
            self.log_test("Generate Calendar Token", True, f"Token generated: {token[:10]}...")
            return token
        else:
            self.log_test("Generate Calendar Token", False, "Failed to generate token", response)
            return None

    def run_all_tests(self):
        """Run comprehensive test suite"""
        print("🚀 Starting Salon Booking API Tests")
        print("=" * 50)
        
        # Authentication Tests
        print("\n📋 AUTHENTICATION TESTS")
        if not self.test_user_registration():
            return self.print_summary()
        
        if not self.test_user_login():
            return self.print_summary()
        
        if not self.test_admin_login():
            return self.print_summary()
        
        # Public API Tests
        print("\n📋 PUBLIC API TESTS")
        services = self.test_get_services()
        staff = self.test_get_staff()
        
        if not services or not staff:
            print("⚠️  Cannot continue without services and staff data")
            return self.print_summary()
        
        # Use first service and staff for testing
        test_service = services[0]
        test_staff = staff[0]
        
        # Availability Tests
        print("\n📋 AVAILABILITY TESTS")
        slots = self.test_get_availability(test_service['id'], test_staff['id'])
        
        # Coupon Tests
        print("\n📋 COUPON TESTS")
        self.test_coupon_validation()
        
        # Appointment Tests
        print("\n📋 APPOINTMENT TESTS")
        appointment_id = self.test_create_appointment(test_service['id'], test_staff['id'], slots)
        self.test_get_my_appointments()
        
        # Admin Tests
        print("\n📋 ADMIN TESTS")
        admin_appointments = self.test_admin_get_appointments()
        if appointment_id:
            self.test_admin_approve_appointment(appointment_id)
        
        # User Features Tests
        print("\n📋 USER FEATURES TESTS")
        self.test_loyalty_balance()
        self.test_notification_preferences()
        self.test_calendar_token()
        
        return self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {len(self.failed_tests)}")
        print(f"Success Rate: {success_rate:.1f}%")
        
        if self.failed_tests:
            print("\n❌ FAILED TESTS:")
            for i, test in enumerate(self.failed_tests, 1):
                print(f"{i}. {test['test']}: {test['message']}")
        
        print("\n" + "=" * 50)
        
        return 0 if success_rate >= 80 else 1

def main():
    """Main test execution"""
    tester = SalonAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())