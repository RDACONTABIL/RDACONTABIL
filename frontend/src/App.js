import React, { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader } from './components/ui/card';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Avatar, AvatarFallback, AvatarImage } from './components/ui/avatar';
import { Badge } from './components/ui/badge';
import { ScrollArea } from './components/ui/scroll-area';
import { Send, Plus, Search, MoreVertical, Phone, Video, MessageCircle } from 'lucide-react';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

function App() {
  const [chats, setChats] = useState([]);
  const [selectedChat, setSelectedChat] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [newChatName, setNewChatName] = useState('');
  const [showNewChatInput, setShowNewChatInput] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    fetchChats();
  }, []);

  useEffect(() => {
    if (selectedChat) {
      fetchMessages(selectedChat.id);
    }
  }, [selectedChat]);

  const fetchChats = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chats`);
      const data = await response.json();
      setChats(data);
      if (data.length > 0 && !selectedChat) {
        setSelectedChat(data[0]);
      }
    } catch (error) {
      console.error('Erro ao buscar chats:', error);
    }
  };

  const fetchMessages = async (chatId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chats/${chatId}/messages`);
      const data = await response.json();
      setMessages(data);
    } catch (error) {
      console.error('Erro ao buscar mensagens:', error);
    }
  };

  const createChat = async () => {
    if (!newChatName.trim()) return;
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/chats`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: newChatName })
      });
      const newChat = await response.json();
      setChats([newChat, ...chats]);
      setSelectedChat(newChat);
      setNewChatName('');
      setShowNewChatInput(false);
    } catch (error) {
      console.error('Erro ao criar chat:', error);
    }
  };

  const sendMessage = async () => {
    if (!newMessage.trim() || !selectedChat || isLoading) return;

    const messageText = newMessage;
    setNewMessage('');
    setIsLoading(true);

    try {
      await fetch(`${API_BASE_URL}/api/chats/${selectedChat.id}/messages`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: selectedChat.id,
          message: messageText
        })
      });
      
      // Refresh messages and chats
      await fetchMessages(selectedChat.id);
      await fetchChats();
    } catch (error) {
      console.error('Erro ao enviar mensagem:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString('pt-BR', {
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="logo-section">
            <MessageCircle className="logo-icon" />
            <h1 className="logo-text">Empresas</h1>
          </div>
          <Badge variant="secondary" className="ai-badge">
            <span className="ai-dot"></span>
            IA Conectada
          </Badge>
        </div>
      </header>

      <div className="main-layout">
        {/* Sidebar */}
        <div className="sidebar">
          <div className="sidebar-header">
            <div className="search-container">
              <Search className="search-icon" />
              <Input 
                placeholder="Buscar conversas..." 
                className="search-input"
              />
            </div>
            <Button
              onClick={() => setShowNewChatInput(!showNewChatInput)}
              className="new-chat-btn"
              size="sm"
            >
              <Plus className="btn-icon" />
            </Button>
          </div>

          {showNewChatInput && (
            <div className="new-chat-section">
              <Input
                value={newChatName}
                onChange={(e) => setNewChatName(e.target.value)}
                placeholder="Nome do novo chat..."
                className="new-chat-input"
                onKeyPress={(e) => e.key === 'Enter' && createChat()}
              />
              <Button onClick={createChat} size="sm" className="create-btn">
                Criar
              </Button>
            </div>
          )}

          <ScrollArea className="chats-list">
            {chats.map((chat) => (
              <div
                key={chat.id}
                onClick={() => setSelectedChat(chat)}
                className={`chat-item ${selectedChat?.id === chat.id ? 'active' : ''}`}
              >
                <Avatar className="chat-avatar">
                  <AvatarImage src={chat.avatar} alt={chat.name} />
                  <AvatarFallback>{chat.name.charAt(0)}</AvatarFallback>
                </Avatar>
                <div className="chat-info">
                  <div className="chat-header">
                    <h3 className="chat-name">{chat.name}</h3>
                    <span className="chat-time">
                      {formatTime(chat.last_activity)}
                    </span>
                  </div>
                  <p className="chat-last-message">
                    {chat.last_message || 'Nenhuma mensagem ainda'}
                  </p>
                </div>
              </div>
            ))}
          </ScrollArea>
        </div>

        {/* Chat Area */}
        <div className="chat-area">
          {selectedChat ? (
            <>
              {/* Chat Header */}
              <div className="chat-header-bar">
                <div className="chat-info-bar">
                  <Avatar className="chat-avatar-header">
                    <AvatarImage src={selectedChat.avatar} alt={selectedChat.name} />
                    <AvatarFallback>{selectedChat.name.charAt(0)}</AvatarFallback>
                  </Avatar>
                  <div>
                    <h2 className="chat-title">{selectedChat.name}</h2>
                    <p className="chat-status">Online - IA Gemini Ativa</p>
                  </div>
                </div>
                <div className="chat-actions">
                  <Button variant="ghost" size="sm" className="action-btn">
                    <Phone className="action-icon" />
                  </Button>
                  <Button variant="ghost" size="sm" className="action-btn">
                    <Video className="action-icon" />
                  </Button>
                  <Button variant="ghost" size="sm" className="action-btn">
                    <MoreVertical className="action-icon" />
                  </Button>
                </div>
              </div>

              {/* Messages */}
              <ScrollArea className="messages-container">
                <div className="messages-list">
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      className={`message ${message.sender === 'user' ? 'user-message' : 'ai-message'}`}
                    >
                      <Avatar className="message-avatar">
                        <AvatarImage src={message.avatar} alt={message.sender} />
                        <AvatarFallback>
                          {message.sender === 'user' ? 'U' : 'AI'}
                        </AvatarFallback>
                      </Avatar>
                      <div className="message-content">
                        <div className="message-bubble">
                          <p className="message-text">{message.message}</p>
                          <span className="message-time">
                            {formatTime(message.timestamp)}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                  {isLoading && (
                    <div className="message ai-message">
                      <Avatar className="message-avatar">
                        <AvatarFallback>AI</AvatarFallback>
                      </Avatar>
                      <div className="message-content">
                        <div className="message-bubble loading-message">
                          <div className="typing-indicator">
                            <span></span>
                            <span></span>
                            <span></span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </div>
              </ScrollArea>

              {/* Message Input */}
              <div className="message-input-container">
                <div className="input-wrapper">
                  <Input
                    value={newMessage}
                    onChange={(e) => setNewMessage(e.target.value)}
                    placeholder="Digite sua mensagem..."
                    className="message-input"
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                    disabled={isLoading}
                  />
                  <Button
                    onClick={sendMessage}
                    disabled={!newMessage.trim() || isLoading}
                    className="send-button"
                  >
                    <Send className="send-icon" />
                  </Button>
                </div>
              </div>
            </>
          ) : (
            <div className="empty-state">
              <MessageCircle className="empty-icon" />
              <h2 className="empty-title">Bem-vindo ao Empresas</h2>
              <p className="empty-text">
                Selecione uma conversa ou crie uma nova para começar a conversar com IA
              </p>
              <Button 
                onClick={() => setShowNewChatInput(true)}
                className="start-chat-btn"
              >
                <Plus className="btn-icon" />
                Nova Conversa
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;