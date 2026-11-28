import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Calendar, User as UserIcon } from 'lucide-react';
import { apiFetch } from '../api/client';
import type { Article } from '../types';

export function ArticleDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const [article, setArticle] = useState<Article | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    setError(null);
    apiFetch<Article>(`/kb/articles/${slug}`)
      .then(setArticle)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, [slug]);

  if (loading) {
    return <div className="mx-auto max-w-3xl h-64 animate-pulse rounded-xl bg-slate-200" />;
  }

  if (error || !article) {
    return (
      <div className="mx-auto max-w-3xl rounded-xl border border-slate-200 bg-white p-8 text-center">
        <h2 className="text-lg font-semibold text-slate-900">Article not found</h2>
        <p className="mt-2 text-sm text-slate-600">{error || 'This article may have been moved or unpublished.'}</p>
        <Link to="/kb" className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-indigo-600">
          <ArrowLeft className="h-4 w-4" />
          Back to Knowledge Base
        </Link>
      </div>
    );
  }

  return (
    <article className="mx-auto max-w-3xl space-y-6 rounded-xl border border-slate-200 bg-white p-6 sm:p-10 shadow-sm">
      <Link to="/kb" className="inline-flex items-center gap-1.5 text-sm font-medium text-indigo-600 hover:text-indigo-700">
        <ArrowLeft className="h-4 w-4" />
        Back to Knowledge Base
      </Link>

      <header className="space-y-3 border-b border-slate-200 pb-6">
        {article.category_name && (
          <span className="inline-block rounded-md bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700">
            {article.category_name}
          </span>
        )}
        <h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">{article.title}</h1>
        {article.summary && <p className="text-base text-slate-600">{article.summary}</p>}
        <div className="flex flex-wrap items-center gap-4 text-xs text-slate-500 pt-1">
          {article.author_name && (
            <span className="inline-flex items-center gap-1">
              <UserIcon className="h-3.5 w-3.5" />
              {article.author_name}
            </span>
          )}
          <span className="inline-flex items-center gap-1">
            <Calendar className="h-3.5 w-3.5" />
            Updated {new Date(article.updated_at).toLocaleDateString()}
          </span>
        </div>
      </header>

      <div className="prose prose-slate max-w-none whitespace-pre-wrap text-sm leading-relaxed text-slate-800">
        {article.content}
      </div>
    </article>
  );
}
