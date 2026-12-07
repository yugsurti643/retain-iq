import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BrainCircuit, FileSpreadsheet, UserCircle, Users, ArrowUpRight } from 'lucide-react';
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';

type DashboardData = {
  total_customers: number;
  at_risk: number;
  high_risk: number;
  retention_rate: number;
  risk_distribution: Record<string, number>;
};

type AIMetrics = {
  total_requests: number;
  cache_hit_rate: number;
  average_response_ms: number;
  llm_requests: number;
  estimated_cost: number;
  recent_activity: { customer_id: string; role: string; cache_hit: boolean; created_at: string | null }[];
};

const API_URL = 'http://localhost:8000';
const COLORS = ['#10b981', '#f59e0b', '#ef4444'];

export default function Dashboard() {
  const isAdmin = localStorage.getItem('user_role') === 'admin';
  const [data, setData] = useState<DashboardData | null>(null);
  const [aiMetrics, setAiMetrics] = useState<AIMetrics | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (isAdmin) return;
    fetch(`${API_URL}/api/dashboard`, { headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` } })
      .then((response) => {
        if (!response.ok) throw new Error('Could not load dashboard data');
        return response.json();
      })
      .then(setData)
      .catch((loadError: Error) => setError(loadError.message));

    fetch(`${API_URL}/api/ai/metrics`, { headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` } })
      .then((response) => (response.ok ? response.json() : null))
      .then((metrics) => {
        if (metrics) setAiMetrics(metrics);
      });
  }, [isAdmin]);

  if (isAdmin) {
    return (
      <div>
        <p className="eyebrow">Platform administration</p>
        <h1 className="display-title mt-3 text-3xl font-bold text-white">Workspace administration</h1>
        <p className="mt-2 text-slate-400">Manage demo requests, workspace access, and customer activity.</p>

        <div className="mt-8 grid gap-4 lg:grid-cols-3">
          {[{ title: 'Demo requests', description: 'Review and respond to incoming demo requests.', href: '/app/demo-requests', Icon: Users }, { title: 'Workspace access', description: 'Review accounts and manage workspace access.', href: '/app/workspace-users', Icon: UserCircle }, { title: 'Access history', description: 'See which email performed each upload, analysis, and API task.', href: '/app/audit-logs', Icon: FileSpreadsheet }].map(({ title, description, href, Icon }) => (
            <Link key={title} to={href} className="group rounded-3xl border border-white/10 bg-white/[0.02] p-5 shadow-[0_18px_35px_rgba(2,6,23,0.2)] transition hover:border-cyan-300/40 hover:bg-cyan-400/[0.03]">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-cyan-400/10 text-cyan-300">
                <Icon size={20} />
              </div>
              <h2 className="display-title mt-4 text-xl text-white">{title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">{description}</p>
              <span className="mt-4 inline-flex items-center gap-2 text-sm text-cyan-300">Open {title.toLowerCase()} <ArrowUpRight size={14} /></span>
            </Link>
          ))}
        </div>
      </div>
    );
  }

  const chartData = data ? Object.entries(data.risk_distribution).map(([name, value]) => ({ name, value })) : [];

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="eyebrow">Overview / Today</p>
          <h1 className="display-title mt-3 text-4xl font-bold text-white">Good morning, team.</h1>
          <p className="mt-2 text-slate-400">A live view of customer health and churn exposure.</p>
        </div>

        <div className="flex flex-wrap gap-3">
          <Link to="/app/customers" className="inline-flex items-center gap-2 rounded-full border border-cyan-300/30 bg-cyan-400/5 px-4 py-2.5 text-sm font-semibold text-cyan-200 transition hover:border-cyan-300/70">
            <BrainCircuit size={17} /> AI Analysis
          </Link>
          <Link to="/app/upload" className="rounded-full bg-cyan-300 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-cyan-200">Upload CSV <span className="ml-2">↗</span></Link>
        </div>
      </div>

      {error && <p className="mt-6 rounded-2xl border border-red-500/40 bg-red-500/10 p-4 text-red-300">{error}</p>}

      <div className="mt-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ['Total customers', data?.total_customers ?? 0],
          ['At-risk accounts', data?.at_risk ?? 0],
          ['High risk', data?.high_risk ?? 0],
          ['Retention rate', `${data?.retention_rate ?? 0}%`],
        ].map(([label, value], index) => (
          <div key={String(label)} className={`rounded-3xl border p-5 shadow-[0_18px_35px_rgba(2,6,23,0.2)] ${index === 1 ? 'border-amber-300/20 bg-amber-300/[0.04]' : 'border-white/10 bg-white/[0.02]'}`}>
            <div className="flex items-start justify-between">
              <p className="text-sm text-slate-400">{label}</p>
              <span className={`h-2.5 w-2.5 rounded-full ${index === 1 || index === 2 ? 'bg-amber-300' : 'bg-cyan-300'}`} />
            </div>
            <p className="display-title mt-4 text-4xl font-bold text-white">{value}</p>
            <p className="mt-2 text-xs text-slate-500">Updated from latest import</p>
          </div>
        ))}
      </div>

      <section className="mt-6 rounded-[2rem] border border-white/10 bg-white/[0.02] p-6 shadow-[0_18px_35px_rgba(2,6,23,0.18)]" aria-labelledby="ai-performance-heading">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="eyebrow">AI operations</p>
            <h2 id="ai-performance-heading" className="display-title mt-2 text-2xl text-white">Analysis performance</h2>
          </div>
          <p className="text-xs uppercase tracking-[0.18em] text-slate-500">Scoped to this workspace</p>
        </div>

        <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {[
            ['AI requests', aiMetrics?.total_requests ?? 0],
            ['Cache hit rate', `${aiMetrics?.cache_hit_rate ?? 0}%`],
            ['Average response', `${aiMetrics?.average_response_ms ?? 0} ms`],
            ['Estimated AI cost', `$${(aiMetrics?.estimated_cost ?? 0).toFixed(4)}`],
          ].map(([label, value]) => (
            <div key={String(label)} className="rounded-2xl border border-white/10 bg-slate-950/40 p-4">
              <p className="text-xs uppercase tracking-[0.15em] text-slate-400">{label}</p>
              <p className="display-title mt-2 text-2xl font-bold text-white">{value}</p>
            </div>
          ))}
        </div>

        <div className="mt-6 border-t border-white/10 pt-5">
          <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Recent AI activity</h3>
          {aiMetrics?.recent_activity.length ? (
            <div className="mt-3 divide-y divide-white/5">
              {aiMetrics.recent_activity.map((item, index) => (
                <Link key={`${item.customer_id}-${item.created_at}-${index}`} to={`/app/customers/${encodeURIComponent(item.customer_id)}`} className="flex flex-wrap items-center justify-between gap-2 py-3 text-sm text-slate-300 transition hover:text-cyan-200">
                  <span className="font-medium text-white">{item.customer_id}<span className="ml-2 text-xs text-slate-500">{item.role}</span></span>
                  <span className="text-xs text-slate-500">{item.cache_hit ? 'Cached' : 'New analysis'} · {item.created_at ? new Date(item.created_at).toLocaleString() : ''}</span>
                </Link>
              ))}
            </div>
          ) : (
            <p className="mt-2 text-sm text-slate-500">No AI analyses have been run in this workspace.</p>
          )}
        </div>
      </section>

      <div className="mt-6 grid gap-6 lg:grid-cols-[1fr_320px]">
        <div className="rounded-[2rem] border border-white/10 bg-white/[0.02] p-6 shadow-[0_18px_35px_rgba(2,6,23,0.18)]">
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="eyebrow">Portfolio signal</p>
              <h2 className="display-title mt-2 text-2xl text-white">Risk distribution</h2>
            </div>
            <Link to="/app/customers" className="text-sm text-cyan-300 hover:text-cyan-200">View customers ↗</Link>
          </div>

          <div className="mt-4 h-72">
            {chartData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={chartData} dataKey="value" nameKey="name" innerRadius={70} outerRadius={105} paddingAngle={4} isAnimationActive={false}>
                    {chartData.map((entry, index) => <Cell key={entry.name} fill={COLORS[index]} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: '#0b1720', border: '1px solid #164e63', borderRadius: 12 }} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-slate-500">Upload customer data to see risk distribution.</div>
            )}
          </div>
        </div>

        <div className="rounded-[2rem] border border-white/10 bg-white/[0.02] p-6 shadow-[0_18px_35px_rgba(2,6,23,0.18)]">
          <p className="eyebrow">Recommended next step</p>
          <h2 className="display-title mt-2 text-2xl text-white">Turn signals into action.</h2>
          <p className="mt-3 text-sm leading-6 text-slate-400">Prioritize high-risk customers first, then review medium-risk accounts for early retention outreach.</p>
          <Link to="/app/customers" className="mt-6 inline-flex rounded-xl border border-white/15 px-4 py-2.5 text-sm text-slate-200 transition hover:border-cyan-300/60 hover:text-cyan-200">
            Review risk list <span className="ml-2">→</span>
          </Link>
        </div>
      </div>
    </div>
  );
}
