import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { StatusBadge } from '../components/StatusBadge';

export const MessagesPanel: React.FC = () => {
  const [conversations, setConversations] = useState<any[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [text, setText] = useState('');

  const loadConversations = () => {
    api.get('/messages/conversations').then((res) => {
      setConversations(res.data.conversations);
      if (!activeId && res.data.conversations.length > 0) {
        setActiveId(res.data.conversations[0].id);
      }
    });
  };

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    if (!activeId) return;
    api.get(`/messages/conversations/${activeId}`).then((res) => {
      setMessages(res.data.messages);
    });
  }, [activeId]);

  const send = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeId || !text.trim()) return;
    await api.post(`/messages/conversations/${activeId}`, { content: text });
    setText('');
    const res = await api.get(`/messages/conversations/${activeId}`);
    setMessages(res.data.messages);
    loadConversations();
  };

  return (
    <div className="card grid min-h-[460px] overflow-hidden md:grid-cols-3">
      <div className="border-r border-slate-200 p-3 space-y-1">
        <p className="px-2 py-1 text-xs font-bold uppercase text-slate-400">Conversations</p>
        {conversations.length === 0 ? (
          <p className="p-3 text-sm text-slate-500">No conversations yet.</p>
        ) : (
          conversations.map((c) => (
            <button
              key={c.id}
              onClick={() => setActiveId(c.id)}
              className={`w-full rounded-xl p-3 text-left text-sm transition ${
                activeId === c.id ? 'bg-brand-50 text-brand-700' : 'hover:bg-slate-50'
              }`}
            >
              <p className="font-bold">{c.vendor_name} / {c.customer_name}</p>
              <p className="truncate text-xs text-slate-500">{c.subject}</p>
            </button>
          ))
        )}
      </div>
      <div className="flex flex-col md:col-span-2">
        <div className="flex-1 space-y-3 overflow-y-auto p-4">
          {messages.map((m) => (
            <div key={m.id} className="rounded-xl bg-slate-50 p-3 text-sm">
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span className="font-semibold text-slate-600">{m.sender_role}</span>
                <span>{new Date(m.created_at).toLocaleString()}</span>
              </div>
              <p className="mt-1 text-slate-800">{m.content}</p>
            </div>
          ))}
        </div>
        {activeId && (
          <form onSubmit={send} className="flex gap-2 border-t border-slate-200 p-3">
            <input
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Write a message..."
              className="input-field"
            />
            <button type="submit" className="btn-primary">Send</button>
          </form>
        )}
      </div>
    </div>
  );
};

export const SupportTicketsPanel: React.FC = () => {
  const [tickets, setTickets] = useState<any[]>([]);
  const [category, setCategory] = useState('Booking Issue');
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');
  const [msg, setMsg] = useState('');

  const load = () => {
    api.get('/support/tickets').then((res) => setTickets(res.data.tickets));
  };

  useEffect(() => {
    load();
  }, []);

  const createTicket = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/support/tickets', { category, subject, description });
    setSubject('');
    setDescription('');
    setMsg('Support ticket submitted.');
    load();
  };

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="card p-6">
        <h2 className="text-lg font-bold text-slate-900">Create Support Ticket</h2>
        {msg && <div className="mt-3 rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">{msg}</div>}
        <form onSubmit={createTicket} className="mt-4 space-y-3">
          <select value={category} onChange={(e) => setCategory(e.target.value)} className="input-field">
            <option>Booking Issue</option>
            <option>Payment &amp; Refund</option>
            <option>Vendor Complaint</option>
            <option>Account &amp; Verification</option>
            <option>Other</option>
          </select>
          <input required placeholder="Subject" value={subject} onChange={(e) => setSubject(e.target.value)} className="input-field" />
          <textarea required rows={4} placeholder="Describe your issue..." value={description} onChange={(e) => setDescription(e.target.value)} className="input-field" />
          <button type="submit" className="btn-primary">Submit Ticket</button>
        </form>
      </div>

      <div className="card p-6">
        <h2 className="text-lg font-bold text-slate-900">My Support Tickets</h2>
        <div className="mt-4 space-y-3">
          {tickets.length === 0 ? (
            <p className="text-sm text-slate-500">No support tickets yet.</p>
          ) : (
            tickets.map((t) => (
              <div key={t.id} className="rounded-xl border border-slate-200 p-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-500">{t.ticket_code}</span>
                  <StatusBadge status={t.status} />
                </div>
                <h3 className="mt-1 font-bold text-slate-900">{t.subject}</h3>
                <p className="mt-1 text-xs text-slate-600">{t.description}</p>
                {t.replies?.length > 0 && (
                  <div className="mt-3 space-y-1 border-t border-slate-100 pt-2">
                    {t.replies.map((r: any) => (
                      <p key={r.id} className="text-xs text-slate-700">
                        <strong>{r.user_role}:</strong> {r.message}
                      </p>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
