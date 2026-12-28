import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bot, Send, Sparkles, X } from 'lucide-react';
import api from '../services/api';

interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
  mode?: string;
  notice?: string;
  suggestions?: {
    services: { id: number; name: string; vendor_name?: string; price: number; city: string }[];
    products: { id: number; name: string; rental_price: number; available_quantity: number; city: string }[];
  };
}

export const AIAssistantWidget: React.FC = () => {
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState<{ ai_configured: boolean; mode: string } | null>(null);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      text: 'Hi! Ask me anything about Event Ease services, rental equipment, pricing, or how vendor & customer bookings work.',
    },
  ]);

  useEffect(() => {
    if (open && !status) {
      api.get('/ai/status').then((r) => setStatus(r.data)).catch(() => {});
    }
  }, [open, status]);

  const sendQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    const q = input.trim();
    if (!q || loading) return;
    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    setInput('');
    setLoading(true);
    try {
      const res = await api.post('/ai/query', { query: q });
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.data.answer,
          mode: res.data.mode,
          notice: res.data.notice,
          suggestions: res.data.suggestions,
        },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: err.response?.data?.error || 'Could not process your query right now.',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button
        onClick={() => setOpen(true)}
        className="fixed bottom-5 right-5 z-50 inline-flex items-center gap-2 rounded-full bg-slate-900 px-4 py-3 text-sm font-semibold text-white shadow-lg hover:bg-brand-600 transition"
        aria-label="Open Event Ease Assistant"
      >
        <Sparkles className="h-4 w-4 text-brand-300" />
        <span>Ask Event Ease AI</span>
      </button>

      {open && (
        <div className="fixed bottom-5 right-5 z-50 flex h-[520px] w-[360px] max-w-[calc(100vw-2.5rem)] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl">
          <div className="flex items-center justify-between bg-slate-900 px-4 py-3 text-white">
            <div className="flex items-center gap-2">
              <Bot className="h-5 w-5 text-brand-400" />
              <div>
                <p className="text-sm font-bold">Event Ease Query Assistant</p>
                <p className="text-[10px] text-slate-300">
                  {status?.ai_configured ? 'Live Gemini AI Mode' : 'Smart Assistant (Rule-Based Mode)'}
                </p>
              </div>
            </div>
            <button onClick={() => setOpen(false)} className="rounded-lg p-1 hover:bg-white/10">
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="flex-1 space-y-3 overflow-y-auto bg-slate-50 p-3 text-sm">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`rounded-xl p-3 ${
                  m.role === 'user'
                    ? 'ml-8 bg-brand-600 text-white'
                    : 'mr-4 border border-slate-200 bg-white text-slate-800'
                }`}
              >
                {m.notice && (
                  <p className="mb-1.5 rounded bg-amber-50 px-2 py-1 text-[10px] font-semibold text-amber-800">
                    {m.notice}
                  </p>
                )}
                <p className="whitespace-pre-line text-xs leading-relaxed">{m.text}</p>

                {m.suggestions && (m.suggestions.services.length > 0 || m.suggestions.products.length > 0) && (
                  <div className="mt-2 space-y-1 border-t border-slate-100 pt-2">
                    {m.suggestions.services.map((s) => (
                      <Link
                        key={`s-${s.id}`}
                        to={`/services/${s.id}`}
                        onClick={() => setOpen(false)}
                        className="block text-[11px] font-semibold text-brand-600 hover:underline"
                      >
                        View Service: {s.name} (&#8377;{s.price})
                      </Link>
                    ))}
                    {m.suggestions.products.map((p) => (
                      <Link
                        key={`p-${p.id}`}
                        to={`/rent-buy/${p.id}`}
                        onClick={() => setOpen(false)}
                        className="block text-[11px] font-semibold text-emerald-700 hover:underline"
                      >
                        View Rental: {p.name} (&#8377;{p.rental_price}/day)
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {loading && <p className="text-xs text-slate-400">Thinking...</p>}
          </div>

          <form onSubmit={sendQuery} className="flex gap-2 border-t border-slate-200 bg-white p-3">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about services, prices, rentals..."
              className="input-field py-2 text-xs"
            />
            <button type="submit" disabled={loading} className="btn-primary px-3 py-2">
              <Send className="h-4 w-4" />
            </button>
          </form>
        </div>
      )}
    </>
  );
};
