import { useState } from 'react';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  BookOpen,
  HelpCircle,
  LayoutDashboard,
  LifeBuoy,
  LogOut,
  Menu,
  PlusCircle,
  Shield,
  Ticket,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { UserRoleBadge } from './StatusBadges';

export function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition ${
      isActive
        ? 'bg-indigo-50 text-indigo-700'
        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
    }`;

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-6">
            <Link to="/" className="flex items-center gap-2 text-lg font-bold text-slate-900">
              <LifeBuoy className="h-6 w-6 text-indigo-600" />
              <span>SupportHub</span>
            </Link>

            <nav className="hidden md:flex items-center gap-1">
              <NavLink to="/kb" className={navLinkClass}>
                <BookOpen className="h-4 w-4" />
                Knowledge Base
              </NavLink>
              <NavLink to="/faqs" className={navLinkClass}>
                <HelpCircle className="h-4 w-4" />
                FAQs
              </NavLink>

              {user && (
                <>
                  <NavLink to="/dashboard" className={navLinkClass}>
                    <LayoutDashboard className="h-4 w-4" />
                    Dashboard
                  </NavLink>
                  <NavLink to="/tickets" className={navLinkClass}>
                    <Ticket className="h-4 w-4" />
                    {user.role === 'customer' ? 'My Tickets' : 'Ticket Queue'}
                  </NavLink>
                  {user.role === 'customer' && (
                    <NavLink to="/tickets/new" className={navLinkClass}>
                      <PlusCircle className="h-4 w-4" />
                      New Ticket
                    </NavLink>
                  )}
                </>
              )}

              {user?.role === 'admin' && (
                <>
                  <NavLink to="/admin/users" className={navLinkClass}>
                    <Users className="h-4 w-4" />
                    Users
                  </NavLink>
                  <NavLink to="/admin/articles" className={navLinkClass}>
                    <Shield className="h-4 w-4" />
                    Manage KB
                  </NavLink>
                  <NavLink to="/admin/faqs" className={navLinkClass}>
                    <HelpCircle className="h-4 w-4" />
                    Manage FAQs
                  </NavLink>
                </>
              )}
            </nav>
          </div>

          <div className="hidden md:flex items-center gap-3">
            {user ? (
              <>
                <div className="flex items-center gap-2 text-sm">
                  <span className="font-medium text-slate-700">{user.name}</span>
                  <UserRoleBadge role={user.role} />
                </div>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  <LogOut className="h-4 w-4" />
                  Sign out
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-lg px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                >
                  Sign in
                </Link>
                <Link
                  to="/register"
                  className="rounded-lg bg-indigo-600 px-3.5 py-2 text-sm font-medium text-white hover:bg-indigo-700"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>

          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
            aria-label="Toggle navigation"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>

        {mobileOpen && (
          <div className="border-t border-slate-200 bg-white px-4 py-3 md:hidden space-y-1">
            <NavLink to="/kb" className={navLinkClass} onClick={() => setMobileOpen(false)}>
              Knowledge Base
            </NavLink>
            <NavLink to="/faqs" className={navLinkClass} onClick={() => setMobileOpen(false)}>
              FAQs
            </NavLink>
            {user ? (
              <>
                <NavLink to="/dashboard" className={navLinkClass} onClick={() => setMobileOpen(false)}>
                  Dashboard
                </NavLink>
                <NavLink to="/tickets" className={navLinkClass} onClick={() => setMobileOpen(false)}>
                  {user.role === 'customer' ? 'My Tickets' : 'Ticket Queue'}
                </NavLink>
                <NavLink to="/tickets/new" className={navLinkClass} onClick={() => setMobileOpen(false)}>
                  New Ticket
                </NavLink>
                {user.role === 'admin' && (
                  <>
                    <NavLink to="/admin/users" className={navLinkClass} onClick={() => setMobileOpen(false)}>
                      Users
                    </NavLink>
                    <NavLink to="/admin/articles" className={navLinkClass} onClick={() => setMobileOpen(false)}>
                      Manage KB
                    </NavLink>
                    <NavLink to="/admin/faqs" className={navLinkClass} onClick={() => setMobileOpen(false)}>
                      Manage FAQs
                    </NavLink>
                  </>
                )}
                <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
                  <span className="text-sm font-medium text-slate-700">{user.name}</span>
                  <button
                    type="button"
                    onClick={() => {
                      setMobileOpen(false);
                      handleLogout();
                    }}
                    className="text-sm font-medium text-rose-600"
                  >
                    Sign out
                  </button>
                </div>
              </>
            ) : (
              <div className="pt-2 border-t border-slate-100 flex gap-2">
                <Link
                  to="/login"
                  onClick={() => setMobileOpen(false)}
                  className="flex-1 rounded-lg border border-slate-200 px-3 py-2 text-center text-sm font-medium text-slate-700"
                >
                  Sign in
                </Link>
                <Link
                  to="/register"
                  onClick={() => setMobileOpen(false)}
                  className="flex-1 rounded-lg bg-indigo-600 px-3 py-2 text-center text-sm font-medium text-white"
                >
                  Get Started
                </Link>
              </div>
            )}
          </div>
        )}
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-500">
        SupportHub &copy; {new Date().getFullYear()} &middot; Customer Support &amp; Helpdesk Portal
      </footer>
    </div>
  );
}
