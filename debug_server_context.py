#!/usr/bin/env python3
import os
import asyncio
from emergentintegrations.llm.chat import LlmChat, UserMessage

# Get environment variables - same as server.py
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY", "sk-emergent-530D38c7985E0730c5")

# Initialize Gemini chat - exact same function as server.py
def get_gemini_chat(session_id: str) -> LlmChat:
    return LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=session_id,
        system_message="Você é um assistente inteligente e educado integrado ao aplicativo web Empresas. Você é um assistente de departamento que responde aos clientes com educação, gentileza e profissionalismo. Responda sempre em português de forma clara e útil."
    ).with_model("gemini", "gemini-2.0-flash")  # Using Gemini via Emergent LLM Key

async def test_server_context():
    print("🔍 Testing Gemini AI Integration in Server Context...")
    
    try:
        # Simulate the exact server flow
        chat_id = "test-chat-123"
        request_message = "Olá! Como você está? Pode me falar sobre inteligência artificial?"
        
        print(f"Chat ID: {chat_id}")
        print(f"Message: {request_message}")
        
        # Generate AI response using Gemini - exact same code as server.py
        gemini_chat = get_gemini_chat(chat_id)
        user_msg = UserMessage(text=request_message)
        ai_response = await gemini_chat.send_message(user_msg)
        
        print(f"✅ AI Response: {ai_response}")
        return True
        
    except Exception as ai_error:
        print(f"❌ Error generating AI response: {ai_error}")
        print(f"❌ Error type: {type(ai_error).__name__}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_server_context())
    if result:
        print("🎉 Server context Gemini integration is working!")
    else:
        print("⚠️ Server context Gemini integration has issues")