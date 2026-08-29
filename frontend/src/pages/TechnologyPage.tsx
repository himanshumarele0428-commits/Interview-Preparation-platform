import { useEffect, useState } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { ListChecks, Code2, ArrowLeft } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card } from '../components/Common/Card';
import { Badge } from '../components/Common/Badge';
import type { Technology, Difficulty } from '../types';

const difficultyColor: Record<string, 'green' | 'amber' | 'red'> = {
  low: 'green',
  medium: 'amber',
  high: 'red',
};

export default function TechnologyPage() {
  const { slug } = useParams<{ slug: string }>();
  const navigate = useNavigate();
  const [tech, setTech] = useState<Technology | null>(null);
  const [difficulties, setDifficulties] = useState<Difficulty[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([api.get('/technologies'), api.get('/difficulties')])
      .then(([t, d]) => {
        setDifficulties(d.data);
        const found = (t.data as Technology[]).find((x) => x.slug === slug);
        if (found) setTech(found);
        else setError('Technology not found.');
      })
      .catch(() => setError('Failed to load technology.'))
      .finally(() => setLoading(false));
  }, [slug]);

  if (loading) return <Loading message="Loading technology..." />;
  if (error || !tech) return <div className="max-w-7xl mx-auto px-4 py-10"><ErrorState message={error || 'Not found'} /></div>;

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <Link to="/" className="inline-flex items-center gap-2 text-slate-400 hover:text-white text-sm mb-6">
        <ArrowLeft className="w-4 h-4" /> All technologies
      </Link>

      <div className="mb-10">
        <div className="flex items-center gap-3">
          <div
            className="w-12 h-12 rounded-lg flex items-center justify-center"
            style={{ backgroundColor: `${tech.color}1a`, color: tech.color }}
          >
            <Code2 className="w-6 h-6" />
          </div>
          <h1 className="text-3xl font-bold text-white">{tech.name}</h1>
        </div>
        <p className="text-slate-400 mt-3 max-w-2xl">{tech.description}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {difficulties.map((d) => (
          <Card key={d.slug} className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-white capitalize">{d.name}</h2>
              <Badge color={difficultyColor[d.slug]}>{d.name}</Badge>
            </div>
            <div className="space-y-3">
              <button
                onClick={() => navigate(`/quiz/${tech.slug}/${d.slug}`)}
                className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm font-medium transition-colors"
              >
                <ListChecks className="w-4 h-4" /> MCQ Quiz
              </button>
              <button
                onClick={() => navigate(`/coding/${tech.slug}?difficulty=${d.slug}`)}
                className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-slate-800 hover:bg-slate-700 rounded-lg text-sm font-medium transition-colors border border-brand-border"
              >
                <Code2 className="w-4 h-4" /> Coding Interview
              </button>
            </div>
          </Card>
        ))}
      </div>

      <div className="mt-10">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Topics covered</h3>
        <div className="flex flex-wrap gap-2">
          {tech.topics.map((t) => (
            <span key={t.slug} className="px-3 py-1 rounded-full bg-brand-card border border-brand-border text-xs text-slate-300">
              {t.name}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
