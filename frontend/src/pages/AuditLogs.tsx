import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight } from 'lucide-react';

type AuditLog = { id: number; email: string | null; role: string | null; event: string; details: string | null; status_code: number | null; created_at: string };
type AIAuditLog = { id: number; email: string; user_id: number; role: string; customer_id: string; question: string; result_summary: string; risk_level: string | null; churn_probability: number | null; source_ids: string[]; status: string; cache_hit: boolean; latency_ms: number; created_at: string };
type AIAnswer = { explanation?: string; risk_level?: string; churn_probability?: number; evidence?: string[]; suggested_actions?: string[]; sources?: string[] };
type AIHistoryEntry = { id: number; customer_id: string; question: string; answer: AIAnswer; source_ids: string[]; cache_hit: boolean; created_at: string };

const API_URL = 'http://localhost:8000';

export default function AuditLogs() {
	const [logs, setLogs] = useState<AuditLog[]>([]);
	const [aiLogs, setAiLogs] = useState<AIAuditLog[]>([]);
	const [myHistory, setMyHistory] = useState<AIHistoryEntry[]>([]);
	const [error, setError] = useState('');
	const [message, setMessage] = useState('');
	const isAdmin = localStorage.getItem('user_role') === 'admin';
	const hasHistory = isAdmin ? logs.length + aiLogs.length > 0 : myHistory.length > 0;
	const headers = { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` };

	useEffect(() => {
		if (isAdmin) {
			fetch(`${API_URL}/api/audit-logs`, { headers })
				.then((response) => { if (!response.ok) throw new Error(); return response.json(); })
				.then(setLogs)
				.catch(() => setError('Could not load access history'));
			fetch(`${API_URL}/api/ai/audit-logs`, { headers })
				.then((response) => { if (!response.ok) throw new Error(); return response.json(); })
				.then(setAiLogs)
				.catch(() => setError('Could not load AI audit history'));
		} else {
			fetch(`${API_URL}/api/ai/history`, { headers })
				.then((response) => { if (!response.ok) throw new Error(); return response.json(); })
				.then(setMyHistory)
				.catch(() => setError('Could not load your AI history'));
		}
	}, [isAdmin]);

	const clearHistory = async () => {
		const prompt = isAdmin
			? 'Clear all platform access and AI history? This cannot be undone.'
			: 'Clear your saved AI questions and responses? This cannot be undone.';
		if (!window.confirm(prompt)) return;
		const endpoint = isAdmin ? '/api/audit-logs' : '/api/ai/history';
		const response = await fetch(`${API_URL}${endpoint}`, { method: 'DELETE', headers });
		if (!response.ok) { setError('Could not clear history'); return; }
		if (isAdmin) { setLogs([]); setAiLogs([]); setMessage('Platform history cleared.'); }
		else { setMyHistory([]); setMessage('Your AI history was cleared.'); }
	};

	return <div>
		<div className="flex flex-wrap items-end justify-between gap-4">
			<div><p className="eyebrow">{isAdmin ? 'Platform administration' : 'Private to your account'}</p><h1 className="display-title mt-2 text-3xl font-bold text-white">{isAdmin ? 'Access history' : 'My AI history'}</h1><p className="mt-2 text-gray-400">{isAdmin ? 'Key customer sign-ins, uploads, and AI results across workspaces.' : 'Your saved customer questions and AI responses.'}</p></div>
			<button type="button" onClick={clearHistory} disabled={!hasHistory} className="rounded-lg border border-red-500/50 px-4 py-2.5 text-sm text-red-300 hover:bg-red-500/10 disabled:cursor-not-allowed disabled:opacity-40">Clear history</button>
		</div>
		{error && <p role="alert" className="mt-6 text-red-300">{error}</p>}
		{message && <p className="mt-6 rounded-lg border border-emerald-500/40 bg-emerald-500/10 p-4 text-emerald-300">{message}</p>}
		{isAdmin ? <>
			<section className="mt-8" aria-labelledby="access-audit-heading"><h2 id="access-audit-heading" className="text-lg font-semibold text-white">Customer activity</h2><div className="mt-4 overflow-x-auto rounded-lg border border-gray-800 bg-panel/70"><table className="w-full min-w-[680px] text-left text-sm"><thead className="border-b border-gray-800 text-gray-400"><tr><th className="px-5 py-4">Time</th><th className="px-5 py-4">Email</th><th className="px-5 py-4">Task</th><th className="px-5 py-4">Details</th></tr></thead><tbody>{logs.map((log) => <tr key={log.id} className="border-b border-gray-800/70 text-gray-200"><td className="whitespace-nowrap px-5 py-4">{new Date(log.created_at).toLocaleString()}</td><td className="px-5 py-4">{log.email || 'Unknown'}<span className="ml-2 text-xs text-gray-500">{log.role}</span></td><td className="px-5 py-4 font-medium text-white">{log.event === 'LOGIN_SUCCESS' ? 'Signed in' : log.event === 'DATASET_UPLOADED' ? 'Uploaded dataset' : 'Workspace access changed'}</td><td className="px-5 py-4 text-gray-400">{log.details || (log.event === 'LOGIN_SUCCESS' ? 'Successful login' : '-')}</td></tr>)}</tbody></table>{logs.length === 0 && <p className="p-8 text-center text-gray-500">No sign-ins or data tasks recorded yet.</p>}</div></section>
			<section className="mt-10" aria-labelledby="ai-audit-heading"><div><p className="eyebrow">Customer outcomes</p><h2 id="ai-audit-heading" className="display-title mt-2 text-xl font-bold text-white">AI results delivered</h2></div><div className="mt-4 overflow-x-auto rounded-lg border border-gray-800 bg-panel/70"><table className="w-full min-w-[1120px] text-left text-sm"><thead className="border-b border-gray-800 text-gray-400"><tr><th className="px-5 py-4">Time</th><th className="px-5 py-4">Customer email</th><th className="px-5 py-4">Customer record</th><th className="px-5 py-4">Question</th><th className="px-5 py-4">Result delivered</th><th className="px-5 py-4">Sources</th></tr></thead><tbody>{aiLogs.map((log) => <tr key={log.id} className="border-b border-gray-800/70 align-top text-gray-200"><td className="whitespace-nowrap px-5 py-4">{new Date(log.created_at).toLocaleString()}</td><td className="px-5 py-4">{log.email}<span className="block text-xs text-gray-500">{log.role}</span></td><td className="px-5 py-4">{log.customer_id}{log.risk_level && <span className="block text-xs text-gray-500">{log.risk_level}{log.churn_probability !== null ? ` · ${(log.churn_probability * 100).toFixed(1)}%` : ''}</span>}</td><td className="max-w-xs whitespace-normal px-5 py-4">{log.question}</td><td className="max-w-md whitespace-normal px-5 py-4 text-gray-300">{log.result_summary || 'No result summary'}</td><td className="max-w-xs whitespace-normal px-5 py-4 text-xs text-gray-400">{log.source_ids.join(', ') || 'No sources'}</td></tr>)}</tbody></table>{aiLogs.length === 0 && <p className="p-8 text-center text-gray-500">No AI results have been delivered yet.</p>}</div></section>
		</> : <section className="mt-8 space-y-4" aria-label="Your AI responses">
			{myHistory.map((entry) => <article key={entry.id} className="glass-panel p-5"><div className="flex flex-wrap items-start justify-between gap-4"><div><p className="text-xs text-gray-500">{new Date(entry.created_at).toLocaleString()} · {entry.cache_hit ? 'Cached response' : 'New response'}</p><h2 className="display-title mt-2 text-xl font-semibold text-white">Data: {entry.customer_id}</h2><p className="mt-2 text-sm text-slate-300">{entry.answer.risk_level ? `${entry.answer.risk_level} churn risk` : 'Churn analysis'}{entry.answer.churn_probability !== undefined ? ` · ${(entry.answer.churn_probability * 100).toFixed(1)}% probability` : ''}</p></div><Link to={`/app/customers/${encodeURIComponent(entry.customer_id)}`} className="inline-flex shrink-0 items-center gap-2 rounded-lg border border-cyan-300/30 px-3 py-2 text-sm font-medium text-cyan-200 transition hover:border-cyan-300/60 hover:bg-cyan-300/10">View full analysis <ArrowUpRight size={15} /></Link></div><div className="mt-4 border-t border-white/10 pt-4"><p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Question</p><p className="mt-1 text-sm font-medium text-white">{entry.question}</p><p className="mt-3 text-sm leading-6 text-gray-300">{entry.answer.explanation || 'No response summary was saved.'}</p></div>{entry.answer.evidence && entry.answer.evidence.length > 0 && <div className="mt-4"><h3 className="text-xs font-semibold uppercase text-gray-400">Evidence used</h3><ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-gray-300">{entry.answer.evidence.map((fact, index) => <li key={`${entry.id}-${index}`}>{fact}</li>)}</ul></div>}{entry.answer.suggested_actions && entry.answer.suggested_actions.length > 0 && <div className="mt-4"><h3 className="text-xs font-semibold uppercase text-gray-400">Suggested actions</h3><ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-gray-300">{entry.answer.suggested_actions.map((action, index) => <li key={`${entry.id}-action-${index}`}>{action}</li>)}</ul></div>}<p className="mt-4 text-xs text-gray-500">Sources: {entry.source_ids.join(', ') || 'No sources retrieved'}</p></article>)}
			{myHistory.length === 0 && <div className="border-t border-white/10 py-8 text-center text-sm text-gray-500">No saved AI responses yet. Ask a question from a customer’s AI Analysis page.</div>}
		</section>}
	</div>;
}
