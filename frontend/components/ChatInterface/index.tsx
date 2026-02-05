"use client";

import { useState, useEffect, useRef } from 'react';
import { useAuth } from '@/components/auth/auth-provider';
import { sendMessageToChatAPI, getUserConversations } from '@/services/chat_api';

interface Message {
  id?: number;
  role: 'user' | 'assistant';
  content: string;
  tool_calls?: any[];
  created_at?: string;
}

interface Conversation {
  id: number;
  user_id: string;
  created_at: string;
  updated_at: string;
}

const ChatInterface = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [showSidebar, setShowSidebar] = useState(true);
  const messagesEndRef = useRef<null | HTMLDivElement>(null);

  const { user, token, isAuthenticated } = useAuth();

  // Load conversations when user is authenticated
  useEffect(() => {
    if (isAuthenticated && token) {
      loadConversations();
    }
  }, [isAuthenticated, token]);

  // Scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Auto-hide error after 5 seconds
  useEffect(() => {
    if (error) {
      const timer = setTimeout(() => setError(null), 5000);
      return () => clearTimeout(timer);
    }
  }, [error]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadConversations = async () => {
    if (!user?.id || !token) return;

    try {
      const data = await getUserConversations(user.id);
      if (data.conversations) {
        setConversations(data.conversations);
      }
    } catch (err: any) {
      console.error('Error loading conversations:', err);
    }
  };

  useEffect(() => {
    if (conversationId && isAuthenticated && token) {
      loadConversation(conversationId);
    }
  }, [conversationId, isAuthenticated, token]);

  const loadConversation = async (convId: number) => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await fetch(`/api/conversations/${convId}/messages`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`Failed to load conversation: ${response.statusText}`);
      }

      const data = await response.json();

      if (data.messages) {
        setMessages(data.messages.map((msg: any) => ({
          id: msg.id,
          role: msg.role,
          content: msg.content,
          tool_calls: msg.tool_calls,
          created_at: msg.created_at,
        })));
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load conversation');
      console.error('Error loading conversation:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const createNewConversation = () => {
    setMessages([]);
    setConversationId(null);
  };

  const switchToConversation = (convId: number) => {
    setConversationId(convId);
  };

  const handleSubmit = async (e: React.FormEvent, retryCount = 0) => {
    e.preventDefault();

    if (!inputValue.trim() || !isAuthenticated || !token || isLoading) {
      return;
    }

    const userMessage: Message = {
      role: 'user',
      content: inputValue,
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await sendMessageToChatAPI(
        inputValue,
        user.id,
        conversationId
      );

      if (!conversationId && response.conversation_id) {
        setConversationId(response.conversation_id);
        await loadConversations();
      }

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.response,
        tool_calls: response.tool_calls,
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err: any) {
      if ((err.message.includes('Network Error') || err.message.includes('500') || err.message.includes('502') || err.message.includes('503')) && retryCount < 3) {
        setTimeout(async () => {
          await handleSubmit(e, retryCount + 1);
        }, 1000 * (retryCount + 1));
        return;
      }

      setError(err.message || 'Failed to send message');
      console.error('Error sending message:', err);
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString([], { month: 'short', day: 'numeric' });
  };

  const formatTime = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] max-w-7xl mx-auto overflow-hidden">
      {/* Sidebar for conversation list */}
      <div 
        className={`${
          showSidebar ? 'w-80' : 'w-0'
        } glass-card border-r border-white/10 flex flex-col transition-all duration-300 ease-in-out overflow-hidden`}
      >
        <div className="p-6 border-b border-white/10">
          <h2 className="text-xl font-bold premium-text-gradient">Conversations</h2>
        </div>

        <div className="flex-1 overflow-y-auto custom-scrollbar">
          <button
            onClick={createNewConversation}
            className="w-full text-left px-6 py-4 hover:bg-white/5 transition-all duration-200 border-b border-white/5 group"
          >
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl premium-gradient flex items-center justify-center group-hover:scale-110 transition-transform duration-200">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
              </div>
              <span className="font-semibold text-white">New Conversation</span>
            </div>
          </button>

          {conversations.map((conv) => (
            <button
              key={conv.id}
              onClick={() => switchToConversation(conv.id)}
              className={`w-full text-left px-6 py-4 hover:bg-white/5 transition-all duration-200 border-b border-white/5 group ${
                conversationId === conv.id ? 'bg-white/10 border-l-4 border-violet-500' : ''
              }`}
            >
              <div className="flex items-center gap-3">
                <div className={`w-10 h-10 rounded-xl ${
                  conversationId === conv.id ? 'premium-gradient' : 'bg-white/10'
                } flex items-center justify-center group-hover:scale-110 transition-transform duration-200`}>
                  <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="font-medium text-white truncate">Conversation #{conv.id}</div>
                  <div className="text-xs text-gray-400 mt-1">
                    {formatDate(conv.updated_at)} at {formatTime(conv.updated_at)}
                  </div>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Main chat area */}
      <div className="flex-1 flex flex-col min-w-0 glass-card">
        {/* Chat header */}
        <div className="px-6 py-4 border-b border-white/10 flex justify-between items-center backdrop-blur-xl">
          <div>
            <h2 className="text-xl font-bold premium-text-gradient">Chat with AI Assistant</h2>
            {conversationId && (
              <p className="text-sm text-gray-400 mt-1">Conversation #{conversationId}</p>
            )}
          </div>
          <button
            onClick={() => setShowSidebar(!showSidebar)}
            className="p-2 rounded-lg hover:bg-white/10 transition-all duration-200 text-gray-300 hover:text-white group"
            aria-label={showSidebar ? 'Hide conversations' : 'Show conversations'}
          >
            <svg className="w-6 h-6 group-hover:scale-110 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              {showSidebar ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 5l7 7-7 7M5 5l7 7-7 7" />
              )}
            </svg>
          </button>
        </div>

        {/* Messages container */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4 custom-scrollbar">
          {messages.length === 0 && !isLoading && conversationId === null && (
            <div className="flex flex-col items-center justify-center h-full text-center space-y-6 animate-fade-in">
              <div className="w-20 h-20 rounded-2xl premium-gradient flex items-center justify-center">
                <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <div>
                <p className="text-xl text-white font-semibold mb-2">Start a new conversation</p>
                <p className="text-gray-400">Send a message to begin chatting with the AI assistant</p>
              </div>
              <div className="glass-morphism rounded-xl px-6 py-3 border border-white/20">
                <p className="text-sm text-gray-300">💡 Try: <span className="text-violet-400 font-medium">"Add buy groceries to my tasks"</span></p>
              </div>
            </div>
          )}

          {messages.length === 0 && !isLoading && conversationId !== null && (
            <div className="flex flex-col items-center justify-center h-full text-center space-y-4">
              <div className="w-16 h-16 rounded-xl bg-white/10 flex items-center justify-center">
                <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <p className="text-gray-400">This conversation is empty. Send a message to start...</p>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={`${conversationId}-${index}`}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-slide-up`}
            >
              <div
                className={`max-w-[80%] rounded-2xl px-5 py-3 shadow-lg backdrop-blur-sm ${
                  message.role === 'user'
                    ? 'premium-gradient text-white'
                    : 'glass-morphism text-gray-100 border border-white/20'
                }`}
              >
                <div className="whitespace-pre-wrap leading-relaxed">{message.content}</div>
                {message.created_at && (
                  <div className={`text-xs mt-2 ${message.role === 'user' ? 'text-white/70' : 'text-gray-400'}`}>
                    {formatTime(message.created_at)}
                  </div>
                )}
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="flex justify-start animate-slide-up">
              <div className="glass-morphism border border-white/20 rounded-2xl px-5 py-3 shadow-lg">
                <div className="flex space-x-2">
                  <div className="w-2.5 h-2.5 bg-violet-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                  <div className="w-2.5 h-2.5 bg-violet-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                  <div className="w-2.5 h-2.5 bg-violet-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Error display - Toast style */}
        {error && (
          <div className="mx-6 mb-4 animate-slide-up">
            <div className="glass-morphism border border-red-500/50 rounded-xl px-5 py-3 flex items-center justify-between shadow-lg">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg bg-red-500/20 flex items-center justify-center flex-shrink-0">
                  <svg className="w-5 h-5 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <div>
                  <p className="text-sm font-medium text-red-400">Error</p>
                  <p className="text-sm text-gray-300">{error}</p>
                </div>
              </div>
              <button
                onClick={() => setError(null)}
                className="ml-4 p-1 rounded-lg hover:bg-white/10 transition-colors text-gray-400 hover:text-white"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        )}

        {/* Input area */}
        <form onSubmit={handleSubmit} className="border-t border-white/10 p-6 backdrop-blur-xl">
          <div className="flex gap-3">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Type your message..."
              disabled={isLoading || !isAuthenticated}
              className="flex-1 glass-morphism border border-white/20 rounded-xl px-5 py-3 focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent text-white placeholder-gray-400 transition-all duration-200"
            />
            <button
              type="submit"
              disabled={isLoading || !inputValue.trim() || !isAuthenticated}
              className="premium-gradient hover:shadow-lg hover:shadow-violet-500/50 text-white rounded-xl px-8 py-3 font-semibold transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:shadow-none hover:scale-105 active:scale-95"
            >
              {isLoading ? (
                <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
              ) : (
                'Send'
              )}
            </button>
          </div>
          {!isAuthenticated && (
            <p className="text-red-400 text-sm mt-3 flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
              You must be logged in to send messages.
            </p>
          )}
        </form>
      </div>
    </div>
  );
};

export default ChatInterface;