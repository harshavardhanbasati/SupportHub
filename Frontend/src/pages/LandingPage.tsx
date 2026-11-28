import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, BookOpen, HelpCircle, LifeBuoy, Search, ShieldCheck, Ticket } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export function LandingPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [query, setQuery] = useState('');

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = query.trim();
    navigate(trimmed ? `/kb?search=${encodeURIComponent(trimmed)}` : '/kb');
  };

  return (
    <div className="space-y-16">
      <section className="rounded-2xl bg-gradient-to-br from-indigo-600 via-indigo-700 to-slate-900 px-6 py-16 text-center text-white shadow-lg sm:px-12">
        <div className="mx-auto max-w-3xl space-y-6">
          <span className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1 text-xs font-medium text-indigo-100">
            <LifeBuoy className="h-4 w-4" />
            24/7 Support &amp; Self-Service Center
          </span>
          <h1 className="text-3xl font-bold tracking-tight sm:text-5xl">
            How can we help you today?
          </h1>
          <p className="text-base text-indigo-100 sm:text-lg">
            Search our knowledge base, browse frequently asked questions, or submit a support ticket to our team.
          </p>

          <form onSubmit={handleSearch} className="mx-auto flex max-w-xl gap-2">
            <div className="relative flex-1">
              <Search className="pointer-events-none absolute left-3.5 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search help articles..."
                className="w-full rounded-xl border-0 bg-white py-3 pl-11 pr-4 text-sm text-slate-900 placeholder:text-slate-400 focus:ring-2 focus:ring-indigo-300"
              />
            </div>
            <button
              type="submit"
              className="rounded-xl bg-indigo-500 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-400 transition"
            >
              Search
            </button>
          </form>

          <div className="flex flex-wrap justify-center gap-3 pt-2">
            {user ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-semibold text-indigo-700 hover:bg-indigo-50"
              >
                Go to Dashboard
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/register"
                  className="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-semibold text-indigo-700 hover:bg-indigo-50"
                >
                  Create Account
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/login"
                  className="inline-flex items-center gap-2 rounded-xl border border-white/30 px-5 py-2.5 text-sm font-semibold text-white hover:bg-white/10"
                >
                  Sign In
                </Link>
              </>
            )}
          </div>
        </div>
      </section>

      <section className="grid gap-6 md:grid-cols-3">
        <Link
          to="/kb"
          className="group rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-indigo-300 hover:shadow-md"
        >
          <BookOpen className="h-8 w-8 text-indigo-600" />
          <h2 className="mt-4 text-lg font-semibold text-slate-900 group-hover:text-indigo-700">
            Knowledge Base
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Step-by-step guides, troubleshooting walkthroughs, and product documentation.
          </p>
        </Link>

        <Link
          to="/faqs"
          className="group rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-indigo-300 hover:shadow-md"
        >
          <HelpCircle className="h-8 w-8 text-indigo-600" />
          <h2 className="mt-4 text-lg font-semibold text-slate-900 group-hover:text-indigo-700">
            Frequently Asked Questions
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Quick answers to common questions about accounts, billing, and workflows.
          </p>
        </Link>

        <Link
          to={user ? '/tickets/new' : '/login'}
          className="group rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-indigo-300 hover:shadow-md"
        >
          <Ticket className="h-8 w-8 text-indigo-600" />
          <h2 className="mt-4 text-lg font-semibold text-slate-900 group-hover:text-indigo-700">
            Submit a Ticket
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Need direct assistance? Open a ticket, attach files, and track resolution in real time.
          </p>
        </Link>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 sm:p-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <ShieldCheck className="h-8 w-8 shrink-0 text-emerald-600" />
          <div>
            <h3 className="text-base font-semibold text-slate-900">
              Private &amp; Secure Support Workspace
            </h3>
            <p className="mt-1 text-sm text-slate-600">
              Role-based access control, private attachment storage, and full audit history for every ticket.
            </p>
          </div>
        </div>
        <Link
          to={user ? '/tickets' : '/register'}
          className="shrink-0 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          {user ? 'View Tickets' : 'Get Started'}
        </Link>
      </section>
    </div>
  );
}
