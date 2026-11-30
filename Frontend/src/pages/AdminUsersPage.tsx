import { useEffect, useState } from 'react';
import { Search, Users } from 'lucide-react';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';
import type { User, UserRole } from '../types';

const roles: UserRole[] = ['customer', 'agent', 'admin'];

export function AdminUsersPage() {
  const { user: currentUser } = useAuth();
  const [users, setUsers] = useState<User[]>([]);
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [pendingId, setPendingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    setLoading(true);
    setError(null);
    apiFetch<User[]>(`/users/?${params.toString()}`)
      .then(setUsers)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, [search]);

  const updateUser = async (
    target: User,
    action: 'role' | 'activate' | 'deactivate',
    role?: UserRole,
  ) => {
    setPendingId(target.id);
    setError(null);
    try {
      const updated = await apiFetch<User>(
        action === 'role' ? `/users/${target.id}/role` : `/users/${target.id}/${action}`,
        {
          method: 'PATCH',
          ...(action === 'role' ? { body: JSON.stringify({ role }) } : {}),
        },
      );
      setUsers((previous) => previous.map((item) => (item.id === updated.id ? updated : item)));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setPendingId(null);
    }
  };

  const handleSearch = (event: React.FormEvent) => {
    event.preventDefault();
    setSearch(searchInput.trim());
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Manage Users</h1>
          <p className="mt-1 text-sm text-slate-600">Review accounts and manage roles and access.</p>
        </div>
        <form onSubmit={handleSearch} className="flex gap-2">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              value={searchInput}
              onChange={(event) => setSearchInput(event.target.value)}
              placeholder="Search name or email"
              aria-label="Search users"
              className="w-full rounded-lg border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm sm:w-64"
            />
          </div>
          <button type="submit" className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700">
            Search
          </button>
        </form>
      </div>

      {error && <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div>}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        {loading ? (
          <div className="p-8 text-center text-sm text-slate-500">Loading users...</div>
        ) : users.length === 0 ? (
          <div className="p-12 text-center">
            <Users className="mx-auto h-10 w-10 text-slate-400" />
            <p className="mt-3 text-sm text-slate-600">No users found.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-semibold">User</th>
                  <th className="px-5 py-3 font-semibold">Role</th>
                  <th className="px-5 py-3 font-semibold">Status</th>
                  <th className="px-5 py-3 font-semibold">Joined</th>
                  <th className="px-5 py-3 text-right font-semibold">Access</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {users.map((item) => (
                  <tr key={item.id}>
                    <td className="px-5 py-4">
                      <div className="font-medium text-slate-900">{item.name}</div>
                      <div className="text-slate-500">{item.email}</div>
                    </td>
                    <td className="px-5 py-4">
                      <select
                        aria-label={`Role for ${item.name}`}
                        value={item.role}
                        disabled={pendingId === item.id || item.id === currentUser?.id}
                        onChange={(event) => void updateUser(item, 'role', event.target.value as UserRole)}
                        className="rounded-md border border-slate-300 bg-white px-2 py-1.5 capitalize disabled:opacity-60"
                      >
                        {roles.map((role) => <option key={role} value={role}>{role}</option>)}
                      </select>
                    </td>
                    <td className="px-5 py-4">
                      <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${item.is_active ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-600'}`}>
                        {item.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-600">{new Date(item.created_at).toLocaleDateString()}</td>
                    <td className="px-5 py-4 text-right">
                      {item.id === currentUser?.id ? (
                        <span className="text-xs text-slate-400">Current account</span>
                      ) : (
                        <button
                          type="button"
                          disabled={pendingId === item.id}
                          onClick={() => void updateUser(item, item.is_active ? 'deactivate' : 'activate')}
                          className={`text-sm font-medium disabled:opacity-50 ${item.is_active ? 'text-rose-600 hover:text-rose-700' : 'text-indigo-600 hover:text-indigo-700'}`}
                        >
                          {pendingId === item.id ? 'Saving...' : item.is_active ? 'Deactivate' : 'Activate'}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
