import { useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import { ArrowLeft, Code2 } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card } from '../components/Common/Card';
import { Badge } from '../components/Common/Badge';
import type { CodingQuestionListItem } from '../types';

const difficultyColor: Record<string, 'green' | 'amber' | 'red'> = {
  low: 'green',
  medium: 'amber',
  high: 'red',
};

export default function CodingListPage() {
  const { slug } = useParams<{ slug: string }>();
  const [searchParams] = useSearchParams();
  const difficulty = searchParams.get('difficulty');
  const [items, setItems] = useState<CodingQuestionListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/coding/questions', { params: { technology: slug, difficulty } })
      .then((r) => setItems(r.data))
      .catch(() => setError('Failed to load coding questions.'))
      .finally(() => setLoading(false));
  }, [slug, difficulty]);

  if (loading) return <Loading message="Loading coding challenges..." />;
  if (error) return <div className="max-w-5xl mx-auto px-4 py-10"><ErrorState message={error} /></div>;

  return (
    <div className="max-w-5xl mx-auto px-4 py-10">
      <Link to={`/technology/${slug}`} className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm mb-6">
        <ArrowLeft className="w-4 h-4" /> Back to technology
      </Link>

      <h1 className="text-3xl font-bold text-white mb-2">Coding Interview</h1>
      <p className="text-slate-400 mb-8 capitalize">
        {slug} challenges {difficulty ? `· ${difficulty} difficulty` : ''}
      </p>

      {items.length === 0 ? (
        <div className="text-center py-20 text-slate-500">No coding questions found for this selection.</div>
      ) : (
        <div className="space-y-4">
          {items.map((item) => (
            <Link key={item.id} to={`/coding/${slug}/${item.id}`}>
              <Card className="p-5 hover:border-indigo-500/60 hover:shadow-glow transition-all">
                <div className="flex items-center justify-between">
                  <div className="flex items-start gap-4">
                    <div className="w-10 h-10 rounded-lg bg-indigo-500/15 text-indigo-400 flex items-center justify-center flex-shrink-0">
                      <Code2 className="w-5 h-5" />
                    </div>
                    <div>
                      <h2 className="text-lg font-semibold text-white">{item.title}</h2>
                      <p className="text-slate-500 text-sm mt-1 capitalize">{item.topic.replace(/-/g, ' ') || 'Coding'}</p>
                    </div>
                  </div>
                  <Badge color={difficultyColor[item.difficulty]}>{item.difficulty}</Badge>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
