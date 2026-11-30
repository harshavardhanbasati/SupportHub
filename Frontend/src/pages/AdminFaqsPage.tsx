import { FormEvent, useEffect, useState } from 'react';
import { HelpCircle, Plus, Trash2 } from 'lucide-react';
import { apiFetch } from '../api/client';
import type { FAQ, FAQCategory } from '../types';

interface FaqForm {
  category_id: string;
  question: string;
  answer: string;
  display_order: string;
  is_published: boolean;
}

const emptyForm: FaqForm = { category_id: '', question: '', answer: '', display_order: '0', is_published: false };

export function AdminFaqsPage() {
  const [faqs, setFaqs] = useState<FAQ[]>([]);
  const [categories, setCategories] = useState<FAQCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [categoryName, setCategoryName] = useState('');
  const [savingCategory, setSavingCategory] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<FaqForm>(emptyForm);

  const loadFaqs = async () => {
    setLoading(true);
    setError(null);
    try {
      setFaqs(await apiFetch<FAQ[]>('/faqs/manage'));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadFaqs();
    apiFetch<FAQCategory[]>('/faqs/categories')
      .then(setCategories)
      .catch((err: Error) => setError(err.message));
  }, []);

  const resetForm = () => {
    setEditingId(null);
    setForm(emptyForm);
  };

  const editFaq = (faq: FAQ) => {
    setEditingId(faq.id);
    setForm({
      category_id: String(faq.category_id),
      question: faq.question,
      answer: faq.answer,
      display_order: String(faq.display_order),
      is_published: faq.is_published,
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const saveFaq = async (event: FormEvent) => {
    event.preventDefault();
    setSaving(true);
    setError(null);
    const payload = {
      category_id: Number(form.category_id),
      question: form.question,
      answer: form.answer,
      display_order: Number(form.display_order),
      is_published: form.is_published,
    };
    try {
      if (editingId === null) {
        await apiFetch<FAQ>('/faqs/manage', { method: 'POST', body: JSON.stringify(payload) });
      } else {
        await apiFetch<FAQ>(`/faqs/manage/${editingId}`, { method: 'PATCH', body: JSON.stringify(payload) });
      }
      resetForm();
      await loadFaqs();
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
      const category = await apiFetch<FAQCategory>('/faqs/categories', {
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

  const deleteFaq = async (faq: FAQ) => {
    if (!window.confirm(`Delete "${faq.question}"? This cannot be undone.`)) return;
    setError(null);
    try {
      await apiFetch<void>(`/faqs/manage/${faq.id}`, { method: 'DELETE' });
      await loadFaqs();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Manage FAQs</h1>
        <p className="mt-1 text-sm text-slate-600">Create, edit, publish, and organize frequently asked questions.</p>
      </div>

      {error && <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div>}

      <form onSubmit={createCategory} className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-end">
        <label className="flex-1 space-y-1 text-sm font-medium text-slate-700">
          Add FAQ category
          <input required minLength={2} maxLength={100} value={categoryName} onChange={(event) => setCategoryName(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
        </label>
        <button type="submit" disabled={savingCategory} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50">
          {savingCategory ? 'Adding...' : 'Add category'}
        </button>
      </form>

      <form onSubmit={saveFaq} className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold text-slate-900">{editingId === null ? 'New FAQ' : 'Edit FAQ'}</h2>
          {editingId !== null && <button type="button" onClick={resetForm} className="text-sm text-slate-600 hover:text-slate-900">Cancel edit</button>}
        </div>
        {categories.length === 0 ? (
          <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-800">Create an FAQ category before adding questions.</p>
        ) : (
          <>
            <div className="grid gap-4 md:grid-cols-2">
              <label className="space-y-1 text-sm font-medium text-slate-700">
                Category
                <select required value={form.category_id} onChange={(event) => setForm({ ...form, category_id: event.target.value })} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-normal">
                  <option value="" disabled>Select a category</option>
                  {categories.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}
                </select>
              </label>
              <label className="space-y-1 text-sm font-medium text-slate-700">
                Display order
                <input type="number" value={form.display_order} onChange={(event) => setForm({ ...form, display_order: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
              </label>
            </div>
            <label className="block space-y-1 text-sm font-medium text-slate-700">
              Question
              <input required minLength={5} maxLength={300} value={form.question} onChange={(event) => setForm({ ...form, question: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
            </label>
            <label className="block space-y-1 text-sm font-medium text-slate-700">
              Answer
              <textarea required minLength={5} rows={5} value={form.answer} onChange={(event) => setForm({ ...form, answer: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 font-normal" />
            </label>
            <label className="flex items-center gap-2 text-sm text-slate-700">
              <input type="checkbox" checked={form.is_published} onChange={(event) => setForm({ ...form, is_published: event.target.checked })} className="rounded border-slate-300 text-indigo-600" />
              Published
            </label>
            <button type="submit" disabled={saving} className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">
              <Plus className="h-4 w-4" /> {saving ? 'Saving...' : editingId === null ? 'Create FAQ' : 'Save changes'}
            </button>
          </>
        )}
      </form>

      <section className="space-y-3">
        <h2 className="font-semibold text-slate-900">Questions</h2>
        {loading ? <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">Loading FAQs...</div> : faqs.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">
            <HelpCircle className="mx-auto h-10 w-10 text-slate-400" />
            <p className="mt-3 text-sm text-slate-600">No FAQs yet. Create one above.</p>
          </div>
        ) : (
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="divide-y divide-slate-100">
              {faqs.map((faq) => (
                <div key={faq.id} className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                  <div className="min-w-0">
                    <h3 className="font-medium text-slate-900">{faq.question}</h3>
                    <p className="mt-1 text-xs text-slate-500">{faq.category_name || 'Uncategorized'} · Order {faq.display_order}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-3">
                    <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${faq.is_published ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-600'}`}>{faq.is_published ? 'Published' : 'Draft'}</span>
                    <button type="button" onClick={() => editFaq(faq)} className="text-sm font-medium text-indigo-600 hover:text-indigo-700">Edit</button>
                    <button type="button" onClick={() => void deleteFaq(faq)} aria-label={`Delete ${faq.question}`} className="rounded p-1 text-rose-600 hover:bg-rose-50"><Trash2 className="h-4 w-4" /></button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
