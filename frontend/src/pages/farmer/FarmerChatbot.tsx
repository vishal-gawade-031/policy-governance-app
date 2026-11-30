import React, { useState, useRef, useEffect } from 'react';
import { Bot, Send, Sparkles, BookOpen, AlertCircle, User, RefreshCw } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import api from '../../services/api';
import { ChatbotView } from '../../components/ChatbotView';

const LOAN_QUESTIONS_EN = [
  'What documents are required for crop loans?',
  'How do I apply for a crop loan?',
  'How can I check my loan status?',
  'Why is my application pending?',
  'What is the Scale of Finance?',
  'How is my indicative loan amount calculated?',
  'How do I repay my crop loan?',
];

export const FarmerChatbot: React.FC = () => {
  const [mode, setMode] = useState<'loan' | 'policy'>('loan');
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const sendLoanQuestion = async (qOverride?: string) => {
    const q = (qOverride || input).trim();
    if (!q || loading) return;
    setInput('');
    setMessages((prev) => [...prev, { sender: 'user', message: q }]);
    setLoading(true);
    try {
      const res = await api.post('/api/crop-loans/assistant', {
        question: q,
        language: 'en',
      });
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          message: res.data.answer,
          intent: res.data.intent,
          sources: res.data.sources || [],
          disclaimer: res.data.disclaimer,
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          message: 'Unable to reach Crop Loan AI Assistant right now. Please try again.',
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">
            Farmer AI Crop Loan & Cooperative Policy Assistant
          </h1>
          <p className="text-xs text-slate-500">
            Guidance for crop loan rules, Scale of Finance, documents, loan status & KCS statutes.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-slate-100 p-1 rounded-xl border border-slate-200 self-start">
          <button
            onClick={() => setMode('loan')}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold cursor-pointer ${
              mode === 'loan' ? 'bg-emerald-600 text-white shadow-2xs' : 'text-slate-600'
            }`}
          >
            Crop Loan Assistant
          </button>
          <button
            onClick={() => setMode('policy')}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold cursor-pointer ${
              mode === 'policy' ? 'bg-slate-900 text-white shadow-2xs' : 'text-slate-600'
            }`}
          >
            General KCS Policy RAG
          </button>
        </div>
      </div>

      {mode === 'policy' ? (
        <ChatbotView
          roleTitle="Farmer Policy Assistant"
          defaultQuestions={[
            'What documents are required for membership?',
            'How can I check my membership status?',
            'What is an annual general body meeting?',
            'How can I submit a complaint?',
            'Where can I find society notices?',
            'What are the qualifications to join as a member?',
          ]}
        />
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200/90 shadow-sm flex flex-col h-[720px] overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-slate-900 via-slate-800 to-emerald-950 p-4 text-white flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                <Bot className="w-5 h-5" />
              </div>
              <div>
                <h2 className="font-bold text-base">AI Cooperative Crop Loan Assistant</h2>
                <p className="text-xs text-slate-300">
                  Live application awareness + DLTC Scale of Finance + KCS Act citations
                </p>
              </div>
            </div>
            <button
              onClick={() => setMessages([])}
              className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 cursor-pointer"
              title="Clear chat"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>

          {/* Suggested Crop Loan Questions */}
          <div className="p-3 bg-slate-50 border-b border-slate-200">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-500 mb-2">
              <Sparkles className="w-3.5 h-3.5 text-amber-500" />
              <span>Frequently Asked Crop Loan Questions:</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {LOAN_QUESTIONS_EN.map((q, i) => (
                <button
                  key={i}
                  onClick={() => sendLoanQuestion(q)}
                  disabled={loading}
                  className="text-xs bg-white hover:bg-emerald-50 text-slate-700 hover:text-emerald-800 px-3 py-1.5 rounded-full border border-slate-200 hover:border-emerald-300 font-medium cursor-pointer"
                >
                  • {q}
                </button>
              ))}
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 p-5 overflow-y-auto space-y-4 bg-slate-50/40">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto text-slate-400">
                <Bot className="w-10 h-10 text-emerald-600 mb-3" />
                <p className="text-sm font-semibold text-slate-700">
                  Ask about crop loan documents, status, Scale of Finance, eligibility, or repayment
                </p>
                <p className="text-xs text-slate-500 mt-1">
                  Informational advisory assistant — approval is never guaranteed automatically.
                </p>
              </div>
            ) : (
              messages.map((m, idx) => (
                <div key={idx} className={`flex gap-3 ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                  {m.sender === 'assistant' && (
                    <div className="w-8 h-8 rounded-xl bg-slate-900 text-emerald-400 flex items-center justify-center shrink-0">
                      <Bot className="w-4 h-4" />
                    </div>
                  )}
                  <div className={`max-w-2xl ${m.sender === 'user' ? '' : 'w-full'}`}>
                    {m.sender === 'user' ? (
                      <div className="bg-emerald-700 text-white rounded-2xl rounded-tr-sm px-4 py-2.5 text-sm font-medium">
                        {m.message}
                      </div>
                    ) : (
                      <div className="bg-white rounded-2xl rounded-tl-sm border border-slate-200 shadow-2xs overflow-hidden">
                        <div className="p-4 text-sm text-slate-800 leading-relaxed space-y-2">
                          <ReactMarkdown>{m.message}</ReactMarkdown>
                        </div>
                        {m.sources && m.sources.length > 0 && (
                          <div className="px-4 py-2.5 bg-slate-50 border-t border-slate-100 text-[11px] text-slate-600">
                            <div className="font-bold flex items-center gap-1 mb-1">
                              <BookOpen className="w-3.5 h-3.5 text-blue-600" />
                              <span>Statutory References:</span>
                            </div>
                            {m.sources.map((s: any, sIdx: number) => (
                              <div key={sIdx} className="truncate">
                                • {s.document_name} {s.section ? `(${s.section})` : ''}
                              </div>
                            ))}
                          </div>
                        )}
                        {m.disclaimer && (
                          <div className="px-4 py-2 bg-amber-50/70 border-t border-amber-100 text-[10px] text-amber-900 flex items-center gap-1.5">
                            <AlertCircle className="w-3.5 h-3.5 shrink-0 text-amber-600" />
                            <span>{m.disclaimer}</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                  {m.sender === 'user' && (
                    <div className="w-8 h-8 rounded-xl bg-emerald-600 text-white flex items-center justify-center shrink-0">
                      <User className="w-4 h-4" />
                    </div>
                  )}
                </div>
              ))
            )}
            <div ref={endRef} />
          </div>

          {/* Input */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendLoanQuestion();
            }}
            className="p-4 bg-white border-t border-slate-200 flex items-center gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a question about your crop loan..."
              className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-bold text-sm flex items-center gap-1.5 cursor-pointer"
            >
              <span>Send</span>
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
};
