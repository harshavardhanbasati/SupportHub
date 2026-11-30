import { FormEvent, useCallback, useEffect, useState } from 'react';
import { BookOpen, Plus, Trash2 } from 'lucide-react';
import { apiFetch } from '../api/client';
import type { Article, ArticleCategory, ArticleStatus, PaginatedResponse } from '../types';

interface ArticleForm {
  title: string;
  summary: string;
  content: string;
  category_id: string;
  status: ArticleStatus;
}

const emptyForm: ArticleForm = { title: '', summary: '', content: '', category_id: '', status: 'draft' };
const statuses: ArticleStatus[] = ['draft', 'published', 'archived'];

export function AdminArticlesPage() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [categories, setCategories] = useState<ArticleCategory[]>([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [categoryName, setCategoryName] = useState('');
  const [savingCategory, setSavingCategory] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<ArticleForm>(emptyForm);

  const loadArticles = useCallback(async (requestedPage: number) => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiFetch<PaginatedResponse<Article>>(
        `/kb/manage/articles?page=${requestedPage}&page_size=20`,
      );
      setArticles(result.items);
      setPage(result.page);
      setTotalPages(Math.max(result.total_pages, 1));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadArticles(1);
    apiFetch<ArticleCategory[]>('/kb/categories')
      .then(setCategories)
      .catch((err: Error) => setError(err.message));
  }, [loadArticles]);

  const resetForm = () => {
    setEditingId(null);
    setForm(emptyForm);
  };

  const editArticle = (article: Article) => {
    setEditingId(article.id);
    setForm({
      title: article.title,
      summary: article.summary,
      content: article.content,
      category_id: article.category_id === null ? '' : String(article.category_id),
      status: article.status,
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const saveArticle = async (event: FormEvent) => {
    event.preventDefault();
    setSaving(true);
    setError(null);
    const payload = {
      ...form,
      category_id: form.category_id ? Number(form.category_id) : null,
    };
    try {
      if (editingId === null) {
        await apiFetch<Article>('/kb/manage/articles', { method: 'POST', body: JSON.stringify(payload) });
      } else {
        await apiFetch<Article>(`/kb/manage/articles/${editingId}`, { method: 'PATCH', body: JSON.stringify(payload) });
      }
      resetForm();
      await loadArticles(editingId === null ? 1 : page);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSaving(false);
    }
  };

  const createCategory = async (event: FormEvent) => {
    event.preventDefault();
    setSavingCategory(true);
    setError(null);
    try {
      const category = await apiFetch<ArticleCategory>('/kb/categories', {
        method: 'POST',
        body: JSON.stringify({ name: categoryName.trim() }),
      });
      setCategories((previous) => [...previous, category]);
      setForm((previous) => ({ ...previous, category_id: String(category.id) }));
      setCategoryName('');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSavingCategory(false);
    }
  };

  const deleteArticle = async (article: Article) => {
    if (!window.confirm(`Delete "${article.title}"? This cannot be undone.`)) return;
    setError(null);
    try {
      await apiFetch<void>(`/kb/manage/articles/${article.id}`, { method: 'DELETE' });
      await loadArticles(articles.length === 1 && page > 1 ? page - 1 : page);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Manage Knowledge Base</h1>
        <p className="mt-1 text-sm text-slate-600">Create, edit, publish, and archive help articles.</p>
      </div>

      {error && <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div>}

      <form onSubmit={createCategory} className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-end">
        <label className="flex-1 space-y-1 text-sm font-medium text-slate-700">
          Add article category
          <input required minLength={2} maxLength={100} value={categoryName} onChange={(event) => setCategoryName(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
        </label>
        <button type="submit" disabled={savingCategory} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50">
          {savingCategory ? 'Adding...' : 'Add category'}
        </button>
      </form>

      <form onSubmit={saveArticle} className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold text-slate-900">{editingId === null ? 'New article' : 'Edit article'}</h2>
          {editingId !== null && <button type="button" onClick={resetForm} className="text-sm text-slate-600 hover:text-slate-900">Cancel edit</button>}
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <label className="space-y-1 text-sm font-medium text-slate-700">
            Title
            <input required minLength={3} maxLength={200} value={form.title} onChange={(event) => setForm({ ...form, title: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
          </label>
          <label className="space-y-1 text-sm font-medium text-slate-700">
            Category
            <select value={form.category_id} onChange={(event) => setForm({ ...form, category_id: event.target.value })} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-normal">
              <option value="">Uncategorized</option>
              {categories.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}
            </select>
          </label>
          <label className="space-y-1 text-sm font-medium text-slate-700">
            Summary
            <input maxLength={500} value={form.summary} onChange={(event) => setForm({ ...form, summary: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
          </label>
          <label className="space-y-1 text-sm font-medium text-slate-700">
            Status
            <select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value as ArticleStatus })} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-normal capitalize">
              {statuses.map((status) => <option key={status} value={status}>{status}</option>)}
            </select>
          </label>
        </div>
        <label className="block space-y-1 text-sm font-medium text-slate-700">
          Article content
          <textarea required minLength={10} rows={7} value={form.content} onChange={(event) => setForm({ ...form, content: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
        </label>
        <button type="submit" disabled={saving} className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">
          <Plus className="h-4 w-4" /> {saving ? 'Saving...' : editingId === null ? 'Create article' : 'Save changes'}
        </button>
      </form>

      <section className="space-y-3">
        <h2 className="font-semibold text-slate-900">Articles</h2>
        {loading ? <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">Loading articles...</div> : articles.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">
            <BookOpen className="mx-auto h-10 w-10 text-slate-400" />
            <p className="mt-3 text-sm text-slate-600">No articles yet. Create one above.</p>
          </div>
        ) : (
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="divide-y divide-slate-100">
              {articles.map((article) => (
                <div key={article.id} className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                  <div className="min-w-0">
                    <h3 className="truncate font-medium text-slate-900">{article.title}</h3>
                    <p className="mt-1 text-xs text-slate-500">{article.category_name || 'Uncategorized'} · Updated {new Date(article.updated_at).toLocaleDateString()}</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className={`rounded-full px-2.5 py-1 text-xs font-medium capitalize ${article.status === 'published' ? 'bg-emerald-50 text-emerald-700' : article.status === 'draft' ? 'bg-amber-50 text-amber-700' : 'bg-slate-100 text-slate-600'}`}>{article.status}</span>
                    <button type="button" onClick={() => editArticle(article)} className="text-sm font-medium text-indigo-600 hover:text-indigo-700">Edit</button>
                    <button type="button" onClick={() => void deleteArticle(article)} aria-label={`Delete ${article.title}`} className="rounded p-1 text-rose-600 hover:bg-rose-50"><Trash2 className="h-4 w-4" /></button>
                  </div>
                </div>
              ))}
            </div>
            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-3 border-t border-slate-100 p-3">
                <button type="button" disabled={page <= 1} onClick={() => void loadArticles(page - 1)} className="rounded-md border border-slate-200 px-3 py-1.5 text-sm disabled:opacity-40">Previous</button>
                <span className="text-sm text-slate-600">Page {page} of {totalPages}</span>
                <button type="button" disabled={page >= totalPages} onClick={() => void loadArticles(page + 1)} className="rounded-md border border-slate-200 px-3 py-1.5 text-sm disabled:opacity-40">Next</button>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
