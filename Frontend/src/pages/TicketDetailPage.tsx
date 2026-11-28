import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Download, Lock, Paperclip, Send, Upload } from 'lucide-react';
import { apiFetch, downloadProtectedFile, uploadWithProgress } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { TicketPriorityBadge, TicketStatusBadge } from '../components/StatusBadges';
import type {
  Attachment,
  TicketDetail,
  TicketMessage,
  TicketPriority,
  TicketStatus,
  User,
} from '../types';

export function TicketDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const isStaff = user?.role === 'agent' || user?.role === 'admin';

  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [messages, setMessages] = useState<TicketMessage[]>([]);
  const [attachments, setAttachments] = useState<Attachment[]>([]);
  const [agents, setAgents] = useState<User[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const [replyBody, setReplyBody] = useState('');
  const [isInternal, setIsInternal] = useState(false);
  const [sendingReply, setSendingReply] = useState(false);

  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    setError(null);
    try {
      const [t, msgs, atts] = await Promise.all([
        apiFetch<TicketDetail>(`/tickets/${id}`),
        apiFetch<TicketMessage[]>(`/tickets/${id}/messages/`),
        apiFetch<Attachment[]>(`/tickets/${id}/attachments/`),
      ]);
      setTicket(t);
      setMessages(msgs);
      setAttachments(atts);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load ticket');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  useEffect(() => {
    if (isStaff) {
      apiFetch<User[]>('/users/agents').then(setAgents).catch(() => {});
    }
  }, [isStaff]);

  const handleTicketUpdate = async (patch: {
    status?: TicketStatus;
    priority?: TicketPriority;
    assignee_id?: number | null;
  }) => {
    if (!ticket) return;
    setActionError(null);
    try {
      const updated = await apiFetch<TicketDetail>(`/tickets/${ticket.id}`, {
        method: 'PATCH',
        body: JSON.stringify(patch),
      });
      setTicket(updated);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'Failed to update ticket');
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ticket || !replyBody.trim()) return;
    setActionError(null);
    setSendingReply(true);
    try {
      const msg = await apiFetch<TicketMessage>(`/tickets/${ticket.id}/messages/`, {
        method: 'POST',
        body: JSON.stringify({
          body: replyBody.trim(),
          is_internal: isStaff ? isInternal : false,
        }),
      });
      setMessages((prev) => [...prev, msg]);
      setReplyBody('');
      setIsInternal(false);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'Failed to send message');
    } finally {
      setSendingReply(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !ticket) return;
    setUploadError(null);
    setUploadProgress(0);
    try {
      const uploaded = await uploadWithProgress<Attachment>(
        `/tickets/${ticket.id}/attachments/`,
        file,
        setUploadProgress,
      );
      setAttachments((prev) => [...prev, uploaded]);
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploadProgress(null);
      e.target.value = '';
    }
  };

  if (loading) {
    return <div className="h-72 animate-pulse rounded-xl bg-slate-200" />;
  }

  if (error || !ticket) {
    return (
      <div className="rounded-xl border border-rose-200 bg-rose-50 p-8 text-center">
        <h2 className="text-lg font-semibold text-rose-900">Unable to load ticket</h2>
        <p className="mt-1 text-sm text-rose-700">{error || 'Ticket not found.'}</p>
        <Link to="/tickets" className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-indigo-600">
          <ArrowLeft className="h-4 w-4" />
          Back to Tickets
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Link to="/tickets" className="inline-flex items-center gap-1.5 text-sm font-medium text-indigo-600">
        <ArrowLeft className="h-4 w-4" />
        Back to Tickets
      </Link>

      {actionError && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
          {actionError}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <span className="text-xs font-medium text-slate-500">Ticket #{ticket.id}</span>
                <h1 className="mt-1 text-xl font-bold text-slate-900">{ticket.subject}</h1>
              </div>
              <div className="flex items-center gap-2">
                <TicketPriorityBadge priority={ticket.priority} />
                <TicketStatusBadge status={ticket.status} />
              </div>
            </div>
            <p className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-slate-700">
              {ticket.description}
            </p>
            <div className="mt-4 pt-4 border-t border-slate-100 text-xs text-slate-500 flex flex-wrap gap-4">
              <span>Customer: {ticket.customer_name || `#${ticket.customer_id}`}</span>
              <span>Created: {new Date(ticket.created_at).toLocaleString()}</span>
              <span>Updated: {new Date(ticket.updated_at).toLocaleString()}</span>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
            <h2 className="text-base font-semibold text-slate-900">Conversation</h2>

            {messages.length === 0 ? (
              <p className="text-sm text-slate-500">No replies yet.</p>
            ) : (
              <div className="space-y-3">
                {messages.map((m) => (
                  <div
                    key={m.id}
                    className={`rounded-xl border p-4 ${
                      m.is_internal
                        ? 'border-amber-200 bg-amber-50/70'
                        : m.author_id === user?.id
                        ? 'border-indigo-100 bg-indigo-50/50'
                        : 'border-slate-200 bg-slate-50'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 text-xs">
                      <div className="flex items-center gap-2 font-medium text-slate-800">
                        <span>{m.author_name || `User #${m.author_id}`}</span>
                        {m.is_internal && (
                          <span className="inline-flex items-center gap-1 rounded bg-amber-200/80 px-2 py-0.5 text-[11px] font-semibold text-amber-900">
                            <Lock className="h-3 w-3" />
                            Internal Note
                          </span>
                        )}
                      </div>
                      <span className="text-slate-400">
                        {new Date(m.created_at).toLocaleString()}
                      </span>
                    </div>
                    <p className="mt-2 whitespace-pre-wrap text-sm text-slate-800">{m.body}</p>
                  </div>
                ))}
              </div>
            )}

            <form onSubmit={handleSendMessage} className="space-y-3 pt-3 border-t border-slate-100">
              <textarea
                rows={3}
                value={replyBody}
                onChange={(e) => setReplyBody(e.target.value)}
                placeholder={isInternal ? 'Write an internal note (visible only to staff)...' : 'Write a reply...'}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
              />
              <div className="flex flex-wrap items-center justify-between gap-3">
                {isStaff ? (
                  <label className="inline-flex items-center gap-2 text-sm text-slate-700">
                    <input
                      type="checkbox"
                      checked={isInternal}
                      onChange={(e) => setIsInternal(e.target.checked)}
                      className="rounded border-slate-300 text-amber-600 focus:ring-amber-500"
                    />
                    <Lock className="h-3.5 w-3.5 text-amber-600" />
                    Internal note (hidden from customer)
                  </label>
                ) : (
                  <span />
                )}

                <button
                  type="submit"
                  disabled={sendingReply || !replyBody.trim()}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
                >
                  <Send className="h-4 w-4" />
                  {sendingReply ? 'Sending...' : isInternal ? 'Add Internal Note' : 'Send Reply'}
                </button>
              </div>
            </form>
          </div>
        </div>

        <div className="space-y-6">
          {isStaff && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
                Agent Controls
              </h2>

              <div>
                <label className="block text-xs font-medium text-slate-700">Status</label>
                <select
                  value={ticket.status}
                  onChange={(e) => handleTicketUpdate({ status: e.target.value as TicketStatus })}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="open">Open</option>
                  <option value="in_progress">In Progress</option>
                  <option value="waiting">Waiting</option>
                  <option value="resolved">Resolved</option>
                  <option value="closed">Closed</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700">Priority</label>
                <select
                  value={ticket.priority}
                  onChange={(e) => handleTicketUpdate({ priority: e.target.value as TicketPriority })}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="low">Low</option>
                  <option value="normal">Normal</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700">Assignee</label>
                <select
                  value={ticket.assignee_id ?? ''}
                  onChange={(e) =>
                    handleTicketUpdate({
                      assignee_id: e.target.value ? Number(e.target.value) : null,
                    })
                  }
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="">Unassigned</option>
                  {agents.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.name} ({a.role})
                    </option>
                  ))}
                </select>
              </div>
            </div>
          )}

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
                Attachments
              </h2>
              <label className="inline-flex cursor-pointer items-center gap-1 text-xs font-medium text-indigo-600 hover:text-indigo-700">
                <Upload className="h-3.5 w-3.5" />
                Upload
                <input type="file" className="hidden" onChange={handleFileUpload} />
              </label>
            </div>

            {uploadError && (
              <div className="rounded-lg border border-rose-200 bg-rose-50 p-2.5 text-xs text-rose-700">
                {uploadError}
              </div>
            )}

            {uploadProgress !== null && (
              <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  className="h-full bg-indigo-600 transition-all"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
            )}

            {attachments.length === 0 ? (
              <p className="text-xs text-slate-500">No attachments uploaded.</p>
            ) : (
              <ul className="space-y-2">
                {attachments.map((att) => (
                  <li
                    key={att.id}
                    className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs"
                  >
                    <div className="flex min-w-0 items-center gap-2">
                      <Paperclip className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                      <span className="truncate font-medium text-slate-700">
                        {att.original_name}
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={() =>
                        void downloadProtectedFile(
                          `/attachments/${att.id}/download`,
                          att.original_name,
                        )
                      }
                      className="inline-flex shrink-0 items-center gap-1 text-indigo-600 hover:text-indigo-700"
                    >
                      <Download className="h-3.5 w-3.5" />
                      Download
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
              History
            </h2>
            <ul className="space-y-2 text-xs text-slate-600">
              {ticket.status_history.map((h) => (
                <li key={`st-${h.id}`}>
                  Status: <span className="font-medium">{h.old_status || 'created'}</span> &rarr;{' '}
                  <span className="font-medium text-slate-900">{h.new_status}</span>
                  <div className="text-[11px] text-slate-400">
                    {h.actor_name || `User #${h.changed_by}`} &middot;{' '}
                    {new Date(h.created_at).toLocaleString()}
                  </div>
                </li>
              ))}
              {ticket.assignment_history.map((a) => (
                <li key={`as-${a.id}`}>
                  Assigned: <span className="font-medium">{a.old_assignee_name || 'Unassigned'}</span> &rarr;{' '}
                  <span className="font-medium text-slate-900">{a.new_assignee_name || 'Unassigned'}</span>
                  <div className="text-[11px] text-slate-400">
                    {a.actor_name || `User #${a.changed_by}`} &middot;{' '}
                    {new Date(a.created_at).toLocaleString()}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
