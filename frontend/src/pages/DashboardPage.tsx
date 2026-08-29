import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileCode, Braces, MonitorPlay, ArrowRight, Code2, ListChecks, Sparkles } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card } from '../components/Common/Card';
import type { Technology } from '../types';

const iconMap: Record<string, typeof FileCode> = {
  FileCode,
  Braces,
  MonitorPlay,
};

export default function DashboardPage() {
  const [technologies, setTechnologies] = useState<Technology[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/technologies')
      .then((r) => setTechnologies(r.data))
      .catch(() => setError('Failed to load technologies. Is the backend running?'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loading message="Loading technologies..." />;
  if (error) return <div className="max-w-7xl mx-auto px-4 py-10"><ErrorState message={error} /></div>;

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <div className="text-center mb-12">
        <h1 className="text-3xl md:text-4xl font-bold tracking-tight text-white">
          Ace your next interview
        </h1>
        <p className="text-slate-400 mt-3 max-w-2xl mx-auto">
          Practice multiple-choice quizzes and real coding challenges across JavaScript,
          TypeScript, and Playwright — track your progress and target your weak spots.
        </p>
      </div>

      <div className="mb-8">
        <Link to="/generate">
          <Card className="p-6 bg-gradient-to-r from-indigo-600/20 to-violet-600/20 border-indigo-600/40 hover:border-indigo-500 hover:shadow-glow transition-all">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-lg bg-indigo-500/20 text-indigo-300 flex items-center justify-center">
                  <Sparkles className="w-6 h-6" />
                </div>
                <div>
                  <h2 className="text-lg font-semibold text-white">Generate Practice Questions</h2>
                  <p className="text-slate-400 text-sm mt-1">
                    Create fresh definition, use-case, real-world, and logical questions on demand.
                  </p>
                </div>
              </div>
              <ArrowRight className="w-5 h-5 text-indigo-300" />
            </div>
          </Card>
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {technologies.map((tech) => {
          const Icon = iconMap[tech.icon] || FileCode;
          return (
            <Link key={tech.slug} to={`/technology/${tech.slug}`}>
              <Card className="p-6 hover:border-indigo-500/60 hover:shadow-glow transition-all group h-full">
                <div
                  className="w-12 h-12 rounded-lg flex items-center justify-center mb-4"
                  style={{ backgroundColor: `${tech.color}1a`, color: tech.color }}
                >
                  <Icon className="w-6 h-6" />
                </div>
                <h2 className="text-xl font-semibold text-white group-hover:text-indigo-300 transition-colors">
                  {tech.name}
                </h2>
                <p className="text-slate-400 text-sm mt-2 leading-relaxed">{tech.description}</p>
                <div className="flex items-center gap-4 mt-4 text-xs text-slate-500">
                  <span className="flex items-center gap-1">
                    <ListChecks className="w-3.5 h-3.5" /> {tech.mcq_count} MCQs
                  </span>
                  <span className="flex items-center gap-1">
                    <Code2 className="w-3.5 h-3.5" /> {tech.coding_count} coding
                  </span>
                </div>
                <div className="flex items-center gap-1 text-indigo-400 text-sm mt-4 font-medium">
                  Start practicing <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </Card>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
