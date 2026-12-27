import React, { useState, useEffect, useRef } from 'react';
import { chatService } from '../services/chatService';
import { profileService } from '../services/profileService';
import { 
  MessageSquare, 
  Send, 
  Sparkles, 
  User, 
  RefreshCw, 
  ShieldCheck, 
  Layers,
  ChevronRight,
  Info
} from 'lucide-react';

export const ChatPage = () => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "Hello! I am your SkinMatch AI assistant. I have full context on your saved skin profile, uploaded analyses, and current routine. How can I help you with your skincare today?"
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [sending, setSending] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [profile, setProfile] = useState(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    profileService.getProfile().then(setProfile).catch(() => null);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (e) => {
    if (e) e.preventDefault();
    if (!inputValue.trim() || sending) return;

    const userText = inputValue.trim();
    setInputValue('');
    setMessages((prev) => [...prev, { role: 'user', content: userText }]);
    setSending(true);

    try {
      const res = await chatService.sendMessage(userText, conversationId);
      if (res.conversation_id) {
        setConversationId(res.conversation_id);
      }
      setMessages((prev) => [
        ...prev,
        { 
          role: 'assistant', 
          content: res.reply || res.response || res.content || res.message || 'I have reviewed your profile and updated recommendations.' 
        }
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Apologies, I encountered an issue retrieving the latest agent response. Please try again.' }
      ]);
    } finally {
      setSending(false);
    }
  };

  const quickPrompts = [
    "What order should I apply my morning products?",
    "Can I combine Niacinamide with my current routine?",
    "Suggest a gentle sunscreen suitable for combination skin.",
    "Why does my skin feel dry in the afternoon?"
  ];

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold uppercase tracking-wider mb-2">
            <MessageSquare className="w-3.5 h-3.5" /> Context-Aware Chatbot Agent
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold text-stone-900">
            Skincare AI Assistant
          </h1>
          <p className="text-stone-600 text-sm max-w-xl mt-1">
            Answers your questions using your saved skin profile, historical tracking logs, and ingredient compatibility rules.
          </p>
        </div>

        {/* Profile Context Pill */}
        {profile && (
          <div className="p-3 rounded-2xl bg-white border border-stone-200 text-xs text-stone-700 shadow-sm flex items-center gap-3">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
            <div>
              <span className="font-bold text-stone-900 capitalize">{profile.skin_type || 'Custom'} Skin</span>
              <span className="text-stone-500 text-[11px] block">
                {profile.concerns && profile.concerns.length > 0 ? profile.concerns.join(', ') : 'Profile active'}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Main Chat Box */}
      <div className="bg-white rounded-3xl border border-stone-200 shadow-sm flex flex-col h-[650px] overflow-hidden">
        {/* Messages Stream */}
        <div className="flex-1 p-6 sm:p-8 overflow-y-auto space-y-6">
          {messages.map((m, idx) => {
            const isUser = m.role === 'user';
            return (
              <div key={idx} className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
                <div className={`w-9 h-9 rounded-2xl flex items-center justify-center flex-shrink-0 text-white shadow-sm ${
                  isUser ? 'bg-stone-900' : 'bg-gradient-to-tr from-amber-700 to-rose-500'
                }`}>
                  {isUser ? <User className="w-4 h-4" /> : <Sparkles className="w-4 h-4" />}
                </div>

                <div className={`max-w-[80%] rounded-2xl px-5 py-3.5 text-sm leading-relaxed shadow-sm ${
                  isUser 
                    ? 'bg-stone-900 text-white rounded-tr-none' 
                    : 'bg-stone-50 border border-stone-200/80 text-stone-800 rounded-tl-none whitespace-pre-line'
                }`}>
                  {m.content}
                </div>
              </div>
            );
          })}
          {sending && (
            <div className="flex items-start gap-3">
              <div className="w-9 h-9 rounded-2xl bg-gradient-to-tr from-amber-700 to-rose-500 flex items-center justify-center text-white flex-shrink-0">
                <Sparkles className="w-4 h-4" />
              </div>
              <div className="bg-stone-50 border border-stone-200/80 text-stone-500 rounded-2xl px-5 py-3.5 text-sm flex items-center gap-2">
                <RefreshCw className="w-4 h-4 animate-spin text-stone-400" />
                <span>AI Agent analyzing your context and composing response...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick Prompts */}
        {messages.length <= 2 && (
          <div className="px-6 py-2 bg-stone-50 border-t border-stone-100 flex flex-wrap gap-2">
            {quickPrompts.map((p, i) => (
              <button
                key={i}
                onClick={() => {
                  setInputValue(p);
                }}
                className="px-3 py-1.5 rounded-full bg-white border border-stone-200 text-stone-700 text-xs hover:border-stone-400 transition-colors"
              >
                {p}
              </button>
            ))}
          </div>
        )}

        {/* Input Bar */}
        <form onSubmit={handleSend} className="p-4 sm:p-6 bg-white border-t border-stone-200 flex items-center gap-3">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask about ingredients, routine orders, or personal skincare guidance..."
            className="flex-1 px-5 py-3.5 rounded-2xl border border-stone-300 text-sm focus:outline-none focus:ring-2 focus:ring-stone-900 bg-stone-50/50"
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || sending}
            className="w-12 h-12 rounded-2xl bg-stone-900 hover:bg-stone-800 text-white flex items-center justify-center shadow-md disabled:bg-stone-300 disabled:cursor-not-allowed transition-all flex-shrink-0"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  );
};

