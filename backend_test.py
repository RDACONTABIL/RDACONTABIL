import requests
import sys
import json
from datetime import datetime
import time

class EmpresasAPITester:
    def __init__(self, base_url="https://565b705f-13ed-4af1-986e-3556c33fa33f.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.created_chat_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)

            print(f"   Status Code: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2, default=str)[:200]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out after {timeout} seconds")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root endpoint"""
        success, response = self.run_test(
            "Root Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_get_chats_empty(self):
        """Test getting chats when database might be empty"""
        success, response = self.run_test(
            "Get Chats (Initial)",
            "GET",
            "api/chats",
            200
        )
        if success:
            print(f"   Found {len(response)} existing chats")
        return success

    def test_create_chat(self):
        """Test creating a new chat"""
        test_chat_name = f"Test Chat {datetime.now().strftime('%H%M%S')}"
        success, response = self.run_test(
            "Create Chat",
            "POST",
            "api/chats",
            200,
            data={"name": test_chat_name}
        )
        if success and 'id' in response:
            self.created_chat_id = response['id']
            print(f"   Created chat with ID: {self.created_chat_id}")
            return True
        return False

    def test_get_chats_after_creation(self):
        """Test getting chats after creating one"""
        success, response = self.run_test(
            "Get Chats (After Creation)",
            "GET",
            "api/chats",
            200
        )
        if success:
            print(f"   Found {len(response)} chats after creation")
            # Verify our created chat is in the list
            if self.created_chat_id:
                chat_found = any(chat['id'] == self.created_chat_id for chat in response)
                if chat_found:
                    print(f"   ✅ Created chat found in list")
                else:
                    print(f"   ❌ Created chat NOT found in list")
                    return False
        return success

    def test_get_messages_empty(self):
        """Test getting messages from empty chat"""
        if not self.created_chat_id:
            print("❌ No chat ID available for message testing")
            return False
            
        success, response = self.run_test(
            "Get Messages (Empty Chat)",
            "GET",
            f"api/chats/{self.created_chat_id}/messages",
            200
        )
        if success:
            print(f"   Found {len(response)} messages in new chat")
        return success

    def test_send_message_and_ai_response(self):
        """Test sending a message and getting AI response"""
        if not self.created_chat_id:
            print("❌ No chat ID available for message testing")
            return False

        test_message = "Olá! Como você está? Pode me falar sobre inteligência artificial?"
        
        print(f"   Sending message: '{test_message}'")
        success, response = self.run_test(
            "Send Message (AI Response Test)",
            "POST",
            f"api/chats/{self.created_chat_id}/messages",
            200,
            data={
                "chat_id": self.created_chat_id,
                "message": test_message
            },
            timeout=60  # Longer timeout for AI response
        )
        
        if success:
            print("   ✅ Message sent successfully")
            # Wait a bit for AI to process and respond
            print("   ⏳ Waiting for AI response...")
            time.sleep(3)
            
            # Check if AI responded by getting messages
            success_msgs, messages = self.run_test(
                "Get Messages (After AI Response)",
                "GET",
                f"api/chats/{self.created_chat_id}/messages",
                200
            )
            
            if success_msgs:
                print(f"   Found {len(messages)} messages after sending")
                
                # Look for user message and AI response
                user_messages = [msg for msg in messages if msg['sender'] == 'user']
                ai_messages = [msg for msg in messages if msg['sender'] == 'ai']
                
                print(f"   User messages: {len(user_messages)}")
                print(f"   AI messages: {len(ai_messages)}")
                
                if len(user_messages) >= 1 and len(ai_messages) >= 1:
                    print("   ✅ AI response detected!")
                    latest_ai_msg = ai_messages[-1]
                    print(f"   AI Response: {latest_ai_msg['message'][:100]}...")
                    return True
                else:
                    print("   ❌ AI response not found")
                    return False
            
        return success

    def test_chat_persistence(self):
        """Test that chat data persists"""
        if not self.created_chat_id:
            print("❌ No chat ID available for persistence testing")
            return False

        # Get the chat again to verify it still exists
        success, response = self.run_test(
            "Chat Persistence Check",
            "GET",
            "api/chats",
            200
        )
        
        if success:
            chat_exists = any(chat['id'] == self.created_chat_id for chat in response)
            if chat_exists:
                print("   ✅ Chat persisted successfully")
                # Check if last_message was updated
                our_chat = next((chat for chat in response if chat['id'] == self.created_chat_id), None)
                if our_chat and our_chat.get('last_message'):
                    print(f"   ✅ Last message updated: {our_chat['last_message'][:50]}...")
                return True
            else:
                print("   ❌ Chat not found in persistence check")
                return False
        return False

def main():
    print("🚀 Starting Empresas WhatsApp API Tests")
    print("=" * 50)
    
    tester = EmpresasAPITester()
    
    # Run all tests in sequence
    tests = [
        tester.test_root_endpoint,
        tester.test_get_chats_empty,
        tester.test_create_chat,
        tester.test_get_chats_after_creation,
        tester.test_get_messages_empty,
        tester.test_send_message_and_ai_response,
        tester.test_chat_persistence
    ]
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
            tester.tests_run += 1
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 FINAL RESULTS")
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 ALL TESTS PASSED!")
        return 0
    else:
        print("⚠️  SOME TESTS FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())