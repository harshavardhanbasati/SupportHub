import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PlusCircle, Ticket as TicketIcon } from 'lucide-react';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { TicketPriorityBadge, TicketStatusBadge } from '../components/StatusBadges';
import type { DashboardSummary } from '../types';

export function DashboardPage() {
  const { user } = useAuth();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    apiFetch<DashboardSummary>('/dashboard/summary')
      .then(setSummary)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-48 animate-pulse rounded bg-slate-200" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-28 animate-pulse rounded-xl bg-slate-200" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="rounded-xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">
        {error || 'Unable to load dashboard.'}
      </div>
    );
  }

  const statCards = [
    { label: 'Total Tickets', value: summary.total_tickets },
    { label: 'Open', value: summary.open_tickets },
    { label: 'In Progress', value: summary.in_progress_tickets },
    { label: 'Resolved', value: summary.resolved_tickets },
  ];

  if (user?.role === 'agent' || user?.role === 'admin') {
    statCards.push(
      { label: 'Unassigned', value: summary.unassigned_tickets ?? 0 },
      { label: 'Assigned to Me', value: summary.assigned_to_me ?? 0 },
      { label: 'Urgent Active', value: summary.urgent_tickets ?? 0 },
    );
  }

  if (user?.role === 'admin') {
    statCards.push(
      { label: 'Active Users', value: summary.active_users ?? 0 },
      { label: 'Published Articles', value: summary.published_articles ?? 0 },
      { label: 'Published FAQs', value: summary.published_faqs ?? 0 },
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {user?.name}
          </h1>
          <p className="mt-1 text-sm text-slate-600 capitalize">
            {user?.role} workspace overview
          </p>
        </div>

        <div className="flex gap-2">
          <Link
            to="/tickets"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <TicketIcon className="h-4 w-4" />
            {user?.role === 'customer' ? 'My Tickets' : 'Open Queue'}
          </Link>
          {user?.role === 'customer' && (
            <Link
              to="/tickets/new"
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
            >
              <PlusCircle className="h-4 w-4" />
              New Ticket
            </Link>
          )}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((card) => (
          <div
            key={card.label}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
              {card.label}
            </p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{card.value}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className={user?.role === 'admin' ? 'lg:col-span-2' : 'lg:col-span-3'}>
          <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <h2 className="text-base font-semibold text-slate-900">Recent Tickets</h2>
              <Link to="/tickets" className="text-xs font-medium text-indigo-600 hover:text-indigo-700">
                View all
              </Link>
            </div>
            {summary.recent_tickets.length === 0 ? (
              <div className="p-8 text-center text-sm text-slate-500">
                No tickets yet.
              </div>
            ) : (
              <ul className="divide-y divide-slate-100">
                {summary.recent_tickets.map((t) => (
                  <li key={t.id}>
                    <Link
                      to={`/tickets/${t.id}`}
                      className="flex items-center justify-between gap-4 px-5 py-3.5 hover:bg-slate-50"
                    >
                      <div className="min-w-0">
                        <p className="truncate text-sm font-medium text-slate-900">
                          #{t.id} &middot; {t.subject}
                        </p>
                        <p className="mt-0.5 text-xs text-slate-500">
                          {t.customer_name || 'Customer'} &middot; Updated{' '}
                          {new Date(t.updated_at).toLocaleString()}
                        </p>
                      </div>
                      <div className="flex shrink-0 items-center gap-2">
                        <TicketPriorityBadge priority={t.priority} />
                        <TicketStatusBadge status={t.status} />
                      </div>
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        {user?.role === 'admin' && (
          <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <h2 className="text-base font-semibold text-slate-900">Recent Admin Audit</h2>
              <Link to="/admin/users" className="text-xs font-medium text-indigo-600 hover:text-indigo-700">
                Manage
              </Link>
            </div>
            {summary.recent_audit_logs.length === 0 ? (
              <div className="p-8 text-center text-sm text-slate-500">
                No audit events recorded yet.
              </div>
            ) : (
              <ul className="divide-y divide-slate-100">
                {summary.recent_audit_logs.map((log) => (
                  <li key={log.id} className="px-5 py-3 text-xs">
                    <p className="font-medium text-slate-800">{log.action}</p>
                    <p className="mt-0.5 text-slate-600">{log.details}</p>
                    <p className="mt-1 text-slate-400">
                      {new Date(log.created_at).toLocaleString()}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
