from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import uvicorn
import asyncio
from typing import List, Optional
from datetime import datetime
import uuid
from motor.motor_asyncio import AsyncIOMotorClient
import subprocess
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Install emergentintegrations if not already installed
try:
    from emergentintegrations.llm.chat import LlmChat, UserMessage
except ImportError:
    logger.info("Installing emergentintegrations...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", "emergentintegrations", 
        "--extra-index-url", "https://d33sy5i8bnduwe.cloudfront.net/simple/"
    ])
    from emergentintegrations.llm.chat import LlmChat, UserMessage

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get environment variables
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY", "sk-emergent-530D38c7985E0730c5")

# MongoDB client
client = None
database = None

# Pydantic models
class ChatMessage(BaseModel):
    id: str
    chat_id: str
    sender: str  # 'user' or 'ai'
    message: str
    timestamp: datetime
    avatar: Optional[str] = None

class SendMessageRequest(BaseModel):
    chat_id: str
    message: str

class CreateChatRequest(BaseModel):
    name: str

class Chat(BaseModel):
    id: str
    name: str
    last_message: Optional[str] = None
    last_activity: datetime
    avatar: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    global client, database
    try:
        client = AsyncIOMotorClient(MONGO_URL)
        database = client.empresas_whatsapp
        logger.info("Connected to MongoDB")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")

@app.on_event("shutdown") 
async def shutdown_event():
    if client:
        client.close()

# Initialize Gemini chat
def get_gemini_chat(session_id: str) -> LlmChat:
    try:
        logger.info(f"Initializing Gemini chat for session: {session_id}")
        logger.info(f"Using API key: {EMERGENT_LLM_KEY[:20]}...")
        
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message="Você é um assistente inteligente e educado integrado ao aplicativo web Empresas. Você é um assistente de departamento que responde aos clientes com educação, gentileza e profissionalismo. Responda sempre em português de forma clara e útil."
        ).with_model("gemini", "gemini-2.0-flash")
        
        logger.info("Gemini chat initialized successfully")
        return chat
        
    except Exception as e:
        logger.error(f"Failed to initialize Gemini chat: {e}")
        raise e

# API Routes
@app.get("/")
def read_root():
    return {"message": "Empresas WhatsApp API está funcionando!"}

@app.get("/api/chats", response_model=List[Chat])
async def get_chats():
    try:
        chats_cursor = database.chats.find().sort("last_activity", -1)
        chats = []
        async for chat in chats_cursor:
            chats.append(Chat(
                id=chat["_id"],
                name=chat["name"],
                last_message=chat.get("last_message"),
                last_activity=chat["last_activity"],
                avatar=chat.get("avatar")
            ))
        return chats
    except Exception as e:
        logger.error(f"Error getting chats: {e}")
        raise HTTPException(status_code=500, detail="Erro ao buscar chats")

@app.post("/api/chats", response_model=Chat)
async def create_chat(request: CreateChatRequest):
    try:
        chat_id = str(uuid.uuid4())
        chat_doc = {
            "_id": chat_id,
            "name": request.name,
            "last_message": None,
            "last_activity": datetime.utcnow(),
            "avatar": f"https://ui-avatars.com/api/?name={request.name}&background=10b981&color=fff"
        }
        await database.chats.insert_one(chat_doc)
        return Chat(**chat_doc, id=chat_doc["_id"])
    except Exception as e:
        logger.error(f"Error creating chat: {e}")
        raise HTTPException(status_code=500, detail="Erro ao criar chat")

@app.get("/api/chats/{chat_id}/messages", response_model=List[ChatMessage])
async def get_messages(chat_id: str):
    try:
        messages_cursor = database.messages.find({"chat_id": chat_id}).sort("timestamp", 1)
        messages = []
        async for msg in messages_cursor:
            messages.append(ChatMessage(
                id=msg["_id"],
                chat_id=msg["chat_id"],
                sender=msg["sender"],
                message=msg["message"],
                timestamp=msg["timestamp"],
                avatar=msg.get("avatar")
            ))
        return messages
    except Exception as e:
        logger.error(f"Error getting messages: {e}")
        raise HTTPException(status_code=500, detail="Erro ao buscar mensagens")

@app.post("/api/chats/{chat_id}/messages", response_model=ChatMessage)
async def send_message(chat_id: str, request: SendMessageRequest):
    try:
        # Save user message
        message_id = str(uuid.uuid4())
        user_message_doc = {
            "_id": message_id,
            "chat_id": chat_id,
            "sender": "user",
            "message": request.message,
            "timestamp": datetime.utcnow(),
            "avatar": "https://ui-avatars.com/api/?name=User&background=3b82f6&color=fff"
        }
        await database.messages.insert_one(user_message_doc)

        # Update chat last message
        await database.chats.update_one(
            {"_id": chat_id},
            {
                "$set": {
                    "last_message": request.message,
                    "last_activity": datetime.utcnow()
                }
            }
        )

        # Generate AI response using Gemini
        try:
            logger.info(f"Generating AI response for chat {chat_id}")
            gemini_chat = get_gemini_chat(chat_id)
            user_msg = UserMessage(text=request.message)
            logger.info(f"Sending message to Gemini: {request.message[:50]}...")
            ai_response = await gemini_chat.send_message(user_msg)
            logger.info(f"Received AI response: {ai_response[:50]}...")
            
            # Save AI response
            ai_message_id = str(uuid.uuid4())
            ai_message_doc = {
                "_id": ai_message_id,
                "chat_id": chat_id,
                "sender": "ai",
                "message": ai_response,
                "timestamp": datetime.utcnow(),
                "avatar": "https://ui-avatars.com/api/?name=Gemini&background=10b981&color=fff"
            }
            await database.messages.insert_one(ai_message_doc)

            # Update chat with AI response as last message
            await database.chats.update_one(
                {"_id": chat_id},
                {
                    "$set": {
                        "last_message": ai_response[:50] + "..." if len(ai_response) > 50 else ai_response,
                        "last_activity": datetime.utcnow()
                    }
                }
            )

        except Exception as ai_error:
            logger.error(f"Error generating AI response: {ai_error}")
            logger.error(f"Error type: {type(ai_error).__name__}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            
            # Save error message
            ai_message_id = str(uuid.uuid4())
            ai_message_doc = {
                "_id": ai_message_id,
                "chat_id": chat_id,
                "sender": "ai",
                "message": "Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente.",
                "timestamp": datetime.utcnow(),
                "avatar": "https://ui-avatars.com/api/?name=Gemini&background=ef4444&color=fff"
            }
            await database.messages.insert_one(ai_message_doc)

        return ChatMessage(**user_message_doc, id=user_message_doc["_id"])

    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(status_code=500, detail="Erro ao enviar mensagem")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)