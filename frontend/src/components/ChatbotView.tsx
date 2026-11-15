import React, { useState, useEffect, useRef } from 'react';
import { Send, Bot, User, Sparkles, Scale, AlertCircle, RefreshCw, BookOpen, ChevronDown, ChevronUp, FileText, CheckCircle2 } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import api from '../services/api';
import { ChatMessage, SourceCitation } from '../types';

interface ChatbotViewProps {
  roleTitle?: string;
  defaultQuestions?: string[];
}

export const ChatbotView: React.FC<ChatbotViewProps> = ({
  roleTitle = 'Cooperative Policy Assistant',
  defaultQuestions = [
    'What documents are required for membership?',
    'What is an annual general body meeting?',
    'What records should the society maintain at its registered office?',
    'Who is responsible for auditing the accounts of a cooperative society?',
    'How are disputes referred and settled under Section 70?',
    'What is the notice period required for calling a general body meeting?'
  ]
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [expandedSources, setExpandedSources] = useState<Record<number, boolean>>({});
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const toggleSource = (idx: number) => {
    setExpandedSources((prev) => ({ ...prev, [idx]: !prev[idx] }));
  };

  const handleSend = async (questionToSend?: string) => {
    const q = (questionToSend || input).trim();
    if (!q || loading) return;

    setInput('');
    const userMsg: ChatMessage = { sender: 'user', message: q };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await api.post('/api/chat', { question: q });
      const asstMsg: ChatMessage = {
        sender: 'assistant',
        message: res.data.answer,
        intent: res.data.intent,
        confidence: res.data.confidence,
        sources: res.data.sources,
        disclaimer: res.data.disclaimer,
      };
      setMessages((prev) => [...prev, asstMsg]);
    } catch (err: any) {
      const errorMsg: ChatMessage = {
        sender: 'assistant',
        message: 'Could not connect to the policy assistant. Please make sure the backend server is running.',
        sources: []
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200/90 shadow-sm flex flex-col h-[750px] overflow-hidden">
      {/* Chatbot Header */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-800 to-emerald-950 p-4 text-white flex items-center justify-between border-b border-slate-800">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <h2 className="font-bold text-base flex items-center gap-2">
              {roleTitle}
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                Grounding Active
              </span>
            </h2>
            <p className="text-xs text-slate-300">
              Retrieval-Augmented Generation over Karnataka Co-operative Societies Act 1959, Rules 2013 & Souharda Act 1997
            </p>
          </div>
        </div>
        <button
          onClick={() => setMessages([])}
          className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors text-xs flex items-center gap-1.5 cursor-pointer"
          title="Reset conversation"
        >
          <RefreshCw className="w-4 h-4" />
          <span className="hidden sm:inline">Reset</span>
        </button>
      </div>

      {/* Suggested Questions Pill Carousel */}
      <div className="p-3 bg-slate-50 border-b border-slate-200/80">
        <div className="flex items-center gap-2 mb-2 text-xs font-semibold text-slate-500">
          <Sparkles className="w-3.5 h-3.5 text-amber-500" />
          <span>Suggested Policy & Statutory Queries:</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {defaultQuestions.map((q, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(q)}
              disabled={loading}
              className="text-xs bg-white hover:bg-emerald-50 text-slate-700 hover:text-emerald-800 px-3 py-1.5 rounded-full border border-slate-200 hover:border-emerald-300 transition-all font-medium text-left shadow-2xs cursor-pointer disabled:opacity-50"
            >
              • {q}
            </button>
          ))}
        </div>
      </div>

      {/* Message Feed */}
      <div className="flex-1 p-4 sm:p-6 overflow-y-auto space-y-5 bg-slate-50/50">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-6 max-w-md mx-auto text-slate-400">
            <div className="w-12 h-12 rounded-2xl bg-emerald-100 text-emerald-700 flex items-center justify-center mb-4">
              <Scale className="w-6 h-6" />
            </div>
            <h3 className="font-semibold text-slate-700 text-base mb-1">
              Ask your policy or compliance question
            </h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Every answer retrieves evidence from verified statutory acts and registered bye-laws.
              No hallucinated citations or fabricated legal requirements.
            </p>
          </div>
        ) : (
          messages.map((m, idx) => (
            <div key={idx} className={`flex gap-3 ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
              {m.sender === 'assistant' && (
                <div className="w-8 h-8 rounded-xl bg-slate-900 text-emerald-400 flex items-center justify-center shrink-0 shadow-sm mt-1">
                  <Bot className="w-4 h-4" />
                </div>
              )}

              <div className={`max-w-2xl ${m.sender === 'user' ? 'w-auto' : 'w-full'}`}>
                {m.sender === 'user' ? (
                  <div className="bg-emerald-700 text-white rounded-2xl rounded-tr-sm px-4 py-3 text-sm shadow-sm font-medium">
                    {m.message}
                  </div>
                ) : (
                  <div className="bg-white rounded-2xl rounded-tl-sm border border-slate-200 shadow-sm overflow-hidden text-left">
                    {/* Assistant metadata header */}
                    <div className="bg-slate-50 border-b border-slate-100 px-4 py-2 flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-slate-700">Policy Assistant</span>
                        {m.intent && m.intent !== 'greeting' && m.intent !== 'conversational' && (
                          <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-slate-200 text-slate-700">
                            {m.intent.replace('_', ' ')}
                          </span>
                        )}
                      </div>
                      {m.confidence !== undefined && m.confidence > 0 && (
                        <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                          m.confidence > 0.3
                            ? 'bg-emerald-100 text-emerald-800'
                            : 'bg-amber-100 text-amber-800'
                        }`}>
                          Grounding: {Math.round(m.confidence * 100)}%
                        </span>
                      )}
                    </div>

                    {/* Markdown Body */}
                    <div className="p-4 sm:p-5 text-sm text-slate-800 leading-relaxed space-y-3 font-normal">
                      <ReactMarkdown
                        components={{
                          h1: ({ ...props }) => <h1 className="text-lg font-bold text-slate-900 mt-2 mb-1" {...props} />,
                          h2: ({ ...props }) => <h2 className="text-base font-bold text-slate-900 mt-2 mb-1" {...props} />,
                          h3: ({ ...props }) => <h3 className="text-sm font-bold text-slate-900 mt-2 mb-1" {...props} />,
                          ul: ({ ...props }) => <ul className="list-disc pl-5 space-y-1.5 my-2 text-slate-700" {...props} />,
                          ol: ({ ...props }) => <ol className="list-decimal pl-5 space-y-1.5 my-2 text-slate-700" {...props} />,
                          li: ({ ...props }) => <li className="leading-relaxed" {...props} />,
                          p: ({ ...props }) => <p className="leading-relaxed mb-2 last:mb-0" {...props} />,
                          strong: ({ ...props }) => <strong className="font-semibold text-slate-900" {...props} />,
                          blockquote: ({ ...props }) => <blockquote className="border-l-3 border-emerald-500 pl-3 italic text-slate-600 my-2" {...props} />
                        }}
                      >
                        {m.message}
                      </ReactMarkdown>
                    </div>

                    {/* Collapsible Statutory Citations */}
                    {m.sources && m.sources.length > 0 && (
                      <div className="border-t border-slate-100 bg-slate-50/70 p-3 sm:p-4">
                        <button
                          type="button"
                          onClick={() => toggleSource(idx)}
                          className="w-full flex items-center justify-between text-xs font-semibold text-slate-700 hover:text-emerald-700 transition-colors cursor-pointer"
                        >
                          <div className="flex items-center gap-1.5">
                            <BookOpen className="w-3.5 h-3.5 text-blue-600" />
                            <span>Statutory Sources & Citations ({m.sources.length})</span>
                          </div>
                          <div className="flex items-center gap-1 text-[11px] text-slate-500">
                            <span>{expandedSources[idx] ? 'Hide sources' : 'View sources'}</span>
                            {expandedSources[idx] ? (
                              <ChevronUp className="w-3.5 h-3.5" />
                            ) : (
                              <ChevronDown className="w-3.5 h-3.5" />
                            )}
                          </div>
                        </button>

                        {expandedSources[idx] && (
                          <div className="mt-3 space-y-2 pt-2 border-t border-slate-200">
                            {m.sources.map((src: SourceCitation, sIdx: number) => (
                              <div
                                key={sIdx}
                                className="p-3 rounded-lg border border-slate-200 bg-white text-xs space-y-1.5"
                              >
                                <div className="flex flex-wrap items-center justify-between gap-1">
                                  <span className="font-semibold text-slate-900 flex items-center gap-1">
                                    <FileText className="w-3.5 h-3.5 text-slate-500" />
                                    {src.document_name}
                                  </span>
                                  <div className="flex items-center gap-1.5">
                                    {src.section && (
                                      <span className="text-[10px] font-medium px-1.5 py-0.5 rounded bg-blue-100 text-blue-800">
                                        {src.section}
                                      </span>
                                    )}
                                    {src.page && (
                                      <span className="text-[10px] font-medium px-1.5 py-0.5 rounded bg-slate-100 text-slate-700">
                                        Page {src.page}
                                      </span>
                                    )}
                                  </div>
                                </div>
                                {src.excerpt && (
                                  <p className="text-[11px] text-slate-600 font-mono bg-slate-50 p-2 rounded border border-slate-100 max-h-28 overflow-y-auto leading-relaxed">
                                    "{src.excerpt}"
                                  </p>
                                )}
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}

                    {/* Subtle Disclaimer */}
                    {m.disclaimer && (
                      <div className="px-4 py-2 bg-slate-50 border-t border-slate-100 flex items-center gap-2 text-[10px] text-slate-400">
                        <AlertCircle className="w-3 h-3 text-amber-500 shrink-0" />
                        <span className="truncate">{m.disclaimer}</span>
                      </div>
                    )}
                  </div>
                )}
              </div>

              {m.sender === 'user' && (
                <div className="w-8 h-8 rounded-xl bg-emerald-600 text-white flex items-center justify-center shrink-0 shadow-sm mt-1">
                  <User className="w-4 h-4" />
                </div>
              )}
            </div>
          ))
        )}

        {loading && (
          <div className="flex gap-3 items-center">
            <div className="w-8 h-8 rounded-xl bg-slate-900 text-emerald-400 flex items-center justify-center shrink-0 animate-pulse">
              <Bot className="w-4 h-4" />
            </div>
            <div className="p-3.5 rounded-2xl bg-white border border-slate-200 text-slate-500 text-xs flex items-center gap-2 shadow-2xs">
              <RefreshCw className="w-4 h-4 animate-spin text-emerald-600" />
              <span>Searching authoritative statutory knowledge base & formulating answer...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input bar */}
      <div className="p-4 bg-white border-t border-slate-200">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="flex items-center gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your policy, rule, or compliance inquiry..."
            disabled={loading}
            className="flex-1 px-4 py-3 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent text-sm"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-5 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-semibold text-sm transition-all flex items-center gap-2 shadow-sm cursor-pointer"
          >
            <span>Send</span>
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  );
};
