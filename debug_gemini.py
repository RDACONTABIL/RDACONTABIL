#!/usr/bin/env python3
import os
import asyncio
from emergentintegrations.llm.chat import LlmChat, UserMessage

# Get environment variables
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY", "sk-emergent-530D38c7985E0730c5")

async def test_gemini_integration():
    print("🔍 Testing Gemini AI Integration...")
    print(f"API Key: {EMERGENT_LLM_KEY[:20]}...")
    
    try:
        # Test the exact configuration from server.py
        gemini_chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id="test-session",
            system_message="Você é um assistente inteligente e educado integrado ao aplicativo web Empresas. Você é um assistente de departamento que responde aos clientes com educação, gentileza e profissionalismo. Responda sempre em português de forma clara e útil."
        ).with_model("gemini", "gemini-2.0-flash")
        
        print("✅ LlmChat object created successfully")
        
        # Test sending a message
        user_msg = UserMessage(text="Olá! Como você está?")
        print("📤 Sending test message...")
        
        response = await gemini_chat.send_message(user_msg)
        print(f"✅ AI Response received: {response[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print(f"❌ Error type: {type(e).__name__}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_gemini_integration())
    if result:
        print("🎉 Gemini integration is working!")
    else:
        print("⚠️ Gemini integration has issues")