
import React, { useState, useRef, useEffect } from 'react';
import { askQuestion } from '../api/api';
import { Send, User, Bot, Loader2, MessageSquare, FileText } from 'lucide-react';

const QnAChat = () => {
    const [messages, setMessages] = useState([
        { role: 'ai', content: 'Hello! Ask me anything about the uploaded document.' }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const endRef = useRef(null);

    const scrollToBottom = () => {
        endRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(scrollToBottom, [messages]);

    const handleSend = async () => {
        if (!input.trim()) return;
        
        const userMsg = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const result = await askQuestion(userMsg.content);
            const aiMsg = { 
                role: 'ai', 
                content: result.answer,
                citations: result.citations,
                isFallback: result.answer === "No grounded evidence found."
            };
            setMessages(prev => [...prev, aiMsg]);
        } catch (e) {
            console.error(e);
            setMessages(prev => [...prev, { role: 'ai', content: "Sorry, I encountered an error.", timestamp: new Date() }]);
        } finally {
            setLoading(false);
        }
    };

    return (
    <div className="max-w-4xl mx-auto h-[calc(100vh-140px)] flex flex-col animate-fade-in relative">
       <div className="absolute inset-0 bg-indigo-500/5 blur-[100px] pointer-events-none" />
       
       <div className="mb-6 shrink-0 relative z-10">
        <h1 className="text-3xl font-bold mb-2">
            Ask <span className="text-gradient">Q&A Agent</span>
        </h1>
        <p className="text-slate-400">Context-aware answers grounded in your document.</p>
      </div>

       {/* Chat Window */}
       <div className="flex-1 glass-panel rounded-2xl overflow-hidden flex flex-col relative z-20">
          
          {/* Messages Area */}
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
             {messages.length === 0 && (
                 <div className="h-full flex flex-col items-center justify-center text-slate-500 opacity-60">
                     <MessageSquare className="w-16 h-16 mb-4" />
                     <p>Ask anything about your document...</p>
                 </div>
             )}

             {messages.map((msg, idx) => (
                 <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[85%] rounded-2xl p-4 ${
                        msg.role === 'user' 
                          ? 'bg-gradient-to-br from-indigo-600 to-indigo-700 text-white shadow-lg shadow-indigo-500/20 rounded-tr-none' 
                          : 'bg-slate-800/80 border border-white/5 text-slate-200 rounded-tl-none'
                    }`}>
                        <p className="leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                        
                        {/* Citations */}
                        {msg.citations && msg.citations.length > 0 && (
                            <div className="mt-3 pt-3 border-t border-white/10 flex flex-wrap gap-2">
                                {msg.citations.map((cit, cIdx) => (
                                    <div key={cIdx} className="flex items-center gap-1.5 text-xs bg-white/5 px-2 py-1 rounded text-indigo-300">
                                        <FileText className="w-3 h-3" />
                                        <span>Page {cit.page}</span>
                                    </div>
                                ))}
                            </div>
                        )}
                        
                        <div className={`text-[10px] mt-2 opacity-50 ${msg.role === 'user' ? 'text-indigo-200' : 'text-slate-400'}`}>
                            {msg.timestamp ? new Date(msg.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) : ''}
                        </div>
                    </div>
                 </div>
             ))}
             
             {loading && (
                 <div className="flex justify-start">
                     <div className="bg-slate-800/50 rounded-2xl rounded-tl-none p-4 flex gap-2 items-center">
                         <div className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce" style={{animationDelay: '0ms'}} />
                         <div className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce" style={{animationDelay: '150ms'}} />
                         <div className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce" style={{animationDelay: '300ms'}} />
                     </div>
                 </div>
             )}
             <div ref={endRef} />
          </div>

          {/* Input Area */}
          <div className="p-4 bg-slate-900/50 border-t border-white/5">
              <div className="flex gap-4 relative">
                  <input 
                    type="text" 
                    className="input-field rounded-xl shadow-inner bg-slate-950/50 pr-14"
                    placeholder="Type your question..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                    disabled={loading}
                  />
                  <button 
                    className="absolute right-2 top-2 btn btn-primary rounded-lg p-2 h-min"
                    onClick={handleSend}
                    disabled={loading || !input.trim()}
                  >
                    {loading ? <Loader2 className="animate-spin w-5 h-5" /> : <Send className="w-5 h-5" />}
                  </button>
              </div>
          </div>

       </div>
    </div>
  );
};

export default QnAChat;
