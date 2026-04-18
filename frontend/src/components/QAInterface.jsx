import { useState, useRef, useEffect } from 'react';
import { askQuestion } from '../api/client';
import LatencyBadge from './LatencyBadge';

/**
 * QAInterface — Split-panel Q&A interface with conversation history.
 */
export default function QAInterface() {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversations, setConversations] = useState([]);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversations]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!question.trim() || loading) return;

    const userQ = question.trim();
    setQuestion('');
    setLoading(true);

    // Add user message
    setConversations((prev) => [
      ...prev,
      { type: 'user', content: userQ, timestamp: new Date() },
    ]);

    try {
      const result = await askQuestion(userQ);
      setConversations((prev) => [
        ...prev,
        {
          type: 'assistant',
          content: result.answer,
          sources: result.sources || [],
          latencyMs: result.latency_ms,
          timestamp: new Date(),
        },
      ]);
    } catch (err) {
      setConversations((prev) => [
        ...prev,
        {
          type: 'error',
          content: err.message,
          timestamp: new Date(),
        },
      ]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  // Suggestion questions
  const suggestions = [
    "What fantasy books do you have?",
    "Recommend a book about love and relationships",
    "Which books have the highest ratings?",
    "Tell me about mystery or thriller books",
  ];

  return (
    <div className="animate-fade-in flex flex-col lg:flex-row gap-6 h-[calc(100vh-8rem)]">
      {/* Left Panel — Q&A Chat */}
      <div className="flex-1 flex flex-col glass-card overflow-hidden">
        {/* Chat Header */}
        <div className="px-6 py-4 border-b border-surface-border flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-orange to-brand-orange-dark flex items-center justify-center shadow-glow">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <div>
            <h2 className="text-lg font-bold text-text-primary">Ask AI Assistant</h2>
            <p className="text-xs text-text-muted">Powered by RAG pipeline • Ask anything about the books</p>
          </div>
        </div>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
          {conversations.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center animate-fade-in">
              <div className="w-16 h-16 rounded-2xl bg-brand-orange/10 flex items-center justify-center mb-4">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 text-brand-orange" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-text-primary mb-2">Start a Conversation</h3>
              <p className="text-text-secondary text-sm mb-6 max-w-md">
                Ask questions about books in the database. The AI uses RAG to retrieve relevant information.
              </p>

              {/* Suggestions */}
              <div className="flex flex-wrap gap-2 justify-center max-w-lg">
                {suggestions.map((s, i) => (
                  <button
                    key={i}
                    onClick={() => setQuestion(s)}
                    className="text-xs bg-surface-card hover:bg-surface-card-hover border border-surface-border
                               hover:border-brand-orange/30 text-text-secondary hover:text-brand-orange
                               px-3 py-2 rounded-lg transition-all duration-200"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          {conversations.map((msg, idx) => (
            <div key={idx} className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'} animate-slide-up`}>
              <div className={`max-w-[85%] ${
                msg.type === 'user'
                  ? 'bg-brand-orange text-white rounded-2xl rounded-br-md px-4 py-3'
                  : msg.type === 'error'
                  ? 'bg-red-500/10 border border-red-500/30 text-red-300 rounded-2xl rounded-bl-md px-4 py-3'
                  : 'bg-surface-card border border-surface-border rounded-2xl rounded-bl-md px-4 py-3'
              }`}>
                {msg.type === 'assistant' && msg.latencyMs !== undefined && (
                  <div className="mb-2">
                    <LatencyBadge latencyMs={msg.latencyMs} />
                  </div>
                )}

                <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>

                {/* Sources */}
                {msg.sources && msg.sources.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-surface-border/50">
                    <p className="text-xs text-text-muted mb-2 font-medium uppercase tracking-wider">Sources</p>
                    <div className="space-y-2">
                      {msg.sources.map((source, si) => (
                        <div key={si} className="bg-surface-dark/50 rounded-lg px-3 py-2">
                          <p className="text-xs font-medium text-brand-orange">{source.title}</p>
                          <p className="text-xs text-text-secondary mt-0.5 line-clamp-2">{source.chunk}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}

          {/* Typing Indicator */}
          {loading && (
            <div className="flex justify-start animate-fade-in">
              <div className="bg-surface-card border border-surface-border rounded-2xl rounded-bl-md px-5 py-4">
                <div className="flex items-center gap-1.5">
                  <div className="w-2 h-2 rounded-full bg-brand-orange animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 rounded-full bg-brand-orange animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 rounded-full bg-brand-orange animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <form onSubmit={handleSubmit} className="px-6 py-4 border-t border-surface-border bg-surface-dark/50">
          <div className="flex gap-3">
            <input
              ref={inputRef}
              id="qa-input"
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a question about the books..."
              className="input-field flex-1 text-sm"
              disabled={loading}
            />
            <button
              id="qa-submit"
              type="submit"
              disabled={loading || !question.trim()}
              className="btn-primary flex items-center gap-2 whitespace-nowrap"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
              Send
            </button>
          </div>
        </form>
      </div>

      {/* Right Panel — Info Sidebar */}
      <div className="w-full lg:w-80 flex flex-col gap-4">
        {/* Stats Card */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-text-primary mb-3 flex items-center gap-2">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 text-brand-orange" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            Session Stats
          </h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-xs text-text-secondary">Questions Asked</span>
              <span className="text-sm font-mono font-medium text-text-primary">
                {conversations.filter((c) => c.type === 'user').length}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-xs text-text-secondary">Avg Latency</span>
              <span className="text-sm font-mono font-medium text-text-primary">
                {(() => {
                  const latencies = conversations
                    .filter((c) => c.latencyMs)
                    .map((c) => c.latencyMs);
                  if (latencies.length === 0) return '—';
                  const avg = latencies.reduce((a, b) => a + b, 0) / latencies.length;
                  return avg < 1000 ? `${Math.round(avg)}ms` : `${(avg / 1000).toFixed(1)}s`;
                })()}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-xs text-text-secondary">Sources Cited</span>
              <span className="text-sm font-mono font-medium text-text-primary">
                {conversations.filter((c) => c.sources).reduce((a, c) => a + c.sources.length, 0)}
              </span>
            </div>
          </div>
        </div>

        {/* How it Works */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-text-primary mb-3 flex items-center gap-2">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 text-brand-orange" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            How RAG Works
          </h3>
          <ol className="space-y-3 text-xs text-text-secondary">
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-brand-orange/15 text-brand-orange flex items-center justify-center text-[10px] font-bold">1</span>
              <span>Your question is converted into a vector embedding</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-brand-orange/15 text-brand-orange flex items-center justify-center text-[10px] font-bold">2</span>
              <span>ChromaDB finds the most similar book passages</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-brand-orange/15 text-brand-orange flex items-center justify-center text-[10px] font-bold">3</span>
              <span>Retrieved context is sent to the LLM with your question</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-brand-orange/15 text-brand-orange flex items-center justify-center text-[10px] font-bold">4</span>
              <span>AI generates a grounded answer citing sources</span>
            </li>
          </ol>
        </div>

        {/* Tech Stack */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-text-primary mb-3 flex items-center gap-2">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 text-brand-orange" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
            </svg>
            Tech Stack
          </h3>
          <div className="flex flex-wrap gap-2">
            {['Django', 'ChromaDB', 'Sentence-Transformers', 'LM Studio', 'Selenium', 'React'].map((tech) => (
              <span key={tech} className="badge-grey text-[10px]">{tech}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
