import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Target, TrendingUp, Code2, ListChecks } from 'lucide-react';
import api from '../api/client';
import { Loading } from '../components/Common/Loading';
import { ErrorState } from '../components/Common/ErrorState';
import { Card, StatCard } from '../components/Common/Card';
import type { DashboardResponse } from '../types';

const techColor: Record<string, string> = {
  javascript: '#f7df1e',
  typescript: '#3178c6',
  playwright: '#2ead33',
};

export default function ProgressPage() {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/dashboard')
      .then((r) => setData(r.data))
      .catch(() => setError('Failed to load progress.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loading message="Loading progress..." />;
  if (error || !data) return <div className="max-w-6xl mx-auto px-4 py-10"><ErrorState message={error || 'No data'} /></div>;

  const techData = data.technologies.map((t) => ({
    name: t.technology,
    accuracy: t.accuracy,
    fill: techColor[t.technology] || '#818cf8',
  }));

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-bold text-white mb-2">Progress Dashboard</h1>
      <p className="text-slate-400 mb-8">Your performance across technologies, difficulties, and topics.</p>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard label="Quiz Attempts" value={data.total_quiz_attempts} icon={<ListChecks className="w-5 h-5" />} accent="indigo" />
        <StatCard label="Avg. Score" value={`${data.average_quiz_percentage}%`} icon={<TrendingUp className="w-5 h-5" />} accent="blue" />
        <StatCard label="Coding Solved" value={data.coding_solved} icon={<Code2 className="w-5 h-5" />} accent="green" />
        <StatCard label="Total Submissions" value={data.total_coding_submissions} icon={<Target className="w-5 h-5" />} accent="amber" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Accuracy by Technology</h2>
          {techData.length === 0 ? (
            <p className="text-slate-500 text-center py-10">No quiz data yet.</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={techData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#24304d" />
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={12} />
                <Tooltip
                  cursor={{ fill: 'rgba(99,102,241,0.08)' }}
                  contentStyle={{ background: '#111a2e', border: '1px solid #24304d', borderRadius: '8px', color: '#e2e8f0' }}
                  formatter={(v: number) => [`${v}%`, 'Accuracy']}
                />
                <Bar dataKey="accuracy" radius={[4, 4, 0, 0]}>
                  {techData.map((d, i) => <Cell key={i} fill={d.fill} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Weakest Topics</h2>
          {data.weakest_topics.length === 0 ? (
            <p className="text-slate-500 text-center py-10">No topic data yet.</p>
          ) : (
            <div className="space-y-4">
              {data.weakest_topics.map((t) => (
                <div key={t.topic}>
                  <div className="flex items-center justify-between text-sm mb-1.5">
                    <span className="text-slate-300">{t.topic}</span>
                    <span className="text-slate-400">{t.accuracy}%</span>
                  </div>
                  <div className="w-full bg-slate-800 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${t.accuracy >= 70 ? 'bg-emerald-500' : t.accuracy >= 40 ? 'bg-amber-500' : 'bg-rose-500'}`}
                      style={{ width: `${t.accuracy}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      <Card className="p-5 mb-8">
        <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Recommended Next Step</h2>
        <div className="flex items-start gap-3">
          <Target className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-white font-medium">{data.recommendation.label}</p>
            <p className="text-slate-400 text-sm mt-1">{data.recommendation.reason}</p>
          </div>
        </div>
      </Card>

      <Card className="p-5">
        <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Recent Activity</h2>
        {data.recent_activity.length === 0 ? (
          <p className="text-slate-500 text-center py-8">No activity yet — take your first quiz.</p>
        ) : (
          <div className="space-y-2">
            {data.recent_activity.map((a, i) => (
              <div key={i} className="flex items-center justify-between py-2 border-b border-brand-border last:border-0">
                <div className="flex items-center gap-2">
                  {a.type === 'quiz' ? (
                    <ListChecks className="w-4 h-4 text-indigo-400" />
                  ) : (
                    <Code2 className="w-4 h-4 text-emerald-400" />
                  )}
                  <span className="text-sm text-slate-300">
                    {a.type === 'quiz'
                      ? `Quiz · ${a.technology} · ${a.difficulty}`
                      : `Coding · ${a.technology} · ${a.title}`}
                  </span>
                </div>
                <span className="text-sm text-slate-500">
                  {a.type === 'quiz' ? `${a.percentage}%` : a.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
