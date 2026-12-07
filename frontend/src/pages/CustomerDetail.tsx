import { FormEvent, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

type Customer = {
	customer_id: string;
	tenure: number;
	monthly_charges: number;
	total_charges: number;
	contract: string;
	internet_service: string;
	payment_method: string;
	paperless_billing: string;
	churn_probability: number;
	prediction: number;
	risk_level: string;
	uploaded_at: string | null;
};

type AIAnswer = {
	mode: string;
	risk_level: string;
	churn_probability: number;
	explanation: string;
	important_factors: string[];
	possible_reason: string;
	suggested_actions: string[];
	evidence: string[];
	sources: string[];
	limitations: string[];
	provider_status?: string;
};

type AIResult = { answer: AIAnswer; cache_hit: boolean; llm_called: boolean; latency_ms: number };
type AIConversation = { id?: number; question: string; result: AIResult; created_at?: string };
type SavedAIHistoryEntry = { id: number; question: string; answer: AIAnswer; cache_hit: boolean; llm_called: boolean; latency_ms: number; created_at: string };

const API_URL = 'http://localhost:8000';

export default function CustomerDetail() {
	const { customerId = '' } = useParams();
	const [customer, setCustomer] = useState<Customer | null>(null);
	const [error, setError] = useState('');
	const [aiError, setAiError] = useState('');
	const [question, setQuestion] = useState('');
	const [asking, setAsking] = useState(false);
	const [conversation, setConversation] = useState<AIConversation[]>([]);

	useEffect(() => {
		fetch(`${API_URL}/api/customers/${encodeURIComponent(customerId)}`, {
			headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` },
		})
			.then((response) => {
				if (!response.ok) throw new Error(response.status === 404 ? 'Customer not found' : 'Could not load customer evidence');
				return response.json();
			})
			.then(setCustomer)
			.catch((loadError: Error) => setError(loadError.message));
	}, [customerId]);

	useEffect(() => {
		fetch(`${API_URL}/api/ai/history?customer_id=${encodeURIComponent(customerId)}`, {
			headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` },
		})
			.then((response) => {
				if (!response.ok) throw new Error('Could not load saved AI analyses');
				return response.json();
			})
			.then((entries: SavedAIHistoryEntry[]) => setConversation(entries.map((entry) => ({
				id: entry.id,
				question: entry.question,
				created_at: entry.created_at,
				result: {
					answer: entry.answer,
					cache_hit: entry.cache_hit,
					llm_called: entry.llm_called,
					latency_ms: entry.latency_ms,
				},
			}))))
			.catch((loadError: Error) => setAiError(loadError.message));
	}, [customerId]);

	const askQuestion = async (event: FormEvent) => {
		event.preventDefault();
		const submittedQuestion = question.trim();
		if (!submittedQuestion) return;
		setAsking(true);
		setAiError('');
		try {
			const response = await fetch(`${API_URL}/api/customers/${encodeURIComponent(customerId)}/ai`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
					Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}`,
				},
				body: JSON.stringify({ question: submittedQuestion }),
			});
			const result = await response.json();
			if (!response.ok) throw new Error(result.detail || 'Could not analyze this customer');
			setConversation((current) => [...current, { question: submittedQuestion, result }]);
			setQuestion('');
		} catch (askError) {
			setAiError(askError instanceof Error ? askError.message : 'Could not analyze this customer');
		} finally {
			setAsking(false);
		}
	};

	if (error) return <div><Link to="/app/customers" className="text-sm text-cyan-300 hover:text-cyan-200">Back to customers</Link><p className="mt-6 rounded-lg border border-red-500/40 bg-red-500/10 p-4 text-red-300">{error}</p></div>;
	if (!customer) return <p className="text-sm text-gray-400">Loading customer evidence...</p>;

	const profile = [
		['Tenure', `${customer.tenure} months`],
		['Monthly charges', `$${customer.monthly_charges.toFixed(2)}`],
		['Total charges', `$${customer.total_charges.toFixed(2)}`],
		['Contract', customer.contract],
		['Internet service', customer.internet_service],
		['Payment method', customer.payment_method],
		['Paperless billing', customer.paperless_billing],
	];

	return (
		<div className="max-w-4xl">
			<Link to="/app/customers" className="text-sm text-cyan-300 hover:text-cyan-200">Back to customers</Link>
			<div className="mt-5 flex flex-wrap items-end justify-between gap-4">
				<div><p className="eyebrow">Customer evidence</p><h1 className="display-title mt-2 text-3xl font-bold text-white">{customer.customer_id}</h1></div>
				{customer.uploaded_at && <p className="text-sm text-gray-500">Imported {new Date(customer.uploaded_at).toLocaleString()}</p>}
			</div>

			<section className="glass-panel mt-6 p-6" aria-labelledby="prediction-heading">
				<p className="eyebrow">Stored model output</p>
				<h2 id="prediction-heading" className="display-title mt-2 text-xl font-bold text-white">Churn prediction</h2>
				<div className="mt-5 grid gap-5 sm:grid-cols-2">
					<div><p className="text-sm text-gray-400">Churn probability</p><p className="display-title mt-1 text-3xl font-bold text-white">{(customer.churn_probability * 100).toFixed(1)}%</p></div>
					<div><p className="text-sm text-gray-400">Risk level</p><p className="mt-2 text-lg font-semibold text-white">{customer.risk_level}</p></div>
				</div>
				<p className="mt-5 border-t border-white/10 pt-4 text-sm leading-6 text-gray-400">This is the stored prediction from the existing churn-scoring workflow. It is a model estimate, not a confirmed customer intention.</p>
			</section>

			<section className="mt-6" aria-labelledby="profile-heading">
				<p className="eyebrow">Retrieved from customer record</p>
				<h2 id="profile-heading" className="display-title mt-2 text-xl font-bold text-white">Available profile facts</h2>
				<dl className="mt-4 grid gap-x-8 sm:grid-cols-2">
					{profile.map(([label, value]) => <div key={label} className="flex justify-between gap-4 border-b border-white/10 py-3"><dt className="text-sm text-gray-400">{label}</dt><dd className="text-right text-sm font-medium text-white">{value}</dd></div>)}
				</dl>
			</section>

			<section className="glass-panel mt-8 p-6" aria-labelledby="ai-heading">
				<div className="flex flex-wrap items-start justify-between gap-3">
					<div><p className="eyebrow">Grounded customer assistant</p><h2 id="ai-heading" className="display-title mt-2 text-xl font-bold text-white">AI analysis</h2></div>
					<p className="text-xs text-gray-500">Prediction remains the Random Forest model output</p>
				</div>
				<div className="mt-4 flex flex-wrap gap-2">
					{['Why is this customer at risk?', 'What records support the prediction?', 'Summarize this customer’s history.'].map((suggestion) => <button key={suggestion} type="button" onClick={() => setQuestion(suggestion)} className="rounded-md border border-white/10 px-3 py-2 text-left text-xs text-gray-300 hover:border-cyan-300/50 hover:text-white">{suggestion}</button>)}
				</div>
				<form onSubmit={askQuestion} className="mt-4 flex flex-col gap-3 sm:flex-row">
					<input value={question} onChange={(event) => setQuestion(event.target.value)} maxLength={2000} placeholder="Ask about this customer’s records" className="min-w-0 flex-1 rounded-lg border border-gray-700 bg-gray-900/70 px-4 py-3 text-sm text-white outline-none focus:border-cyan-400" />
					<button type="submit" disabled={asking || !question.trim()} className="rounded-lg bg-cyan-300 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-50">{asking ? 'Analyzing…' : 'Ask AI'}</button>
				</form>
				{aiError && <p role="alert" className="mt-4 rounded-lg border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-300">{aiError}</p>}
				<div className="mt-6 space-y-5">
					{conversation.map(({ id, question: askedQuestion, result, created_at }, index) => <article key={id ?? `${index}-${askedQuestion}`} className="border-t border-white/10 pt-5">
						<p className="text-sm font-medium text-white">{askedQuestion}</p>
						<div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-gray-500">{created_at && <><span>{new Date(created_at).toLocaleString()}</span><span>·</span></>}<span>{result.answer.mode === 'llm_grounded' ? 'LLM response grounded in retrieved records' : 'Evidence-only response'}</span><span>·</span><span>{result.cache_hit ? 'Semantic cache hit' : 'Cache miss'}</span><span>·</span><span>{result.latency_ms.toFixed(0)} ms</span></div>
						{result.answer.provider_status === 'unavailable' && <p className="mt-3 text-sm text-amber-200">The configured AI provider could not be reached; showing retrieved evidence only.</p>}
						<div className="mt-4 grid gap-5 lg:grid-cols-2">
							<div><h3 className="text-xs font-semibold uppercase text-gray-400">Model output</h3><p className="mt-2 text-sm text-white">{result.answer.risk_level} risk · {(result.answer.churn_probability * 100).toFixed(1)}% churn probability</p><p className="mt-2 text-sm leading-6 text-gray-300">{result.answer.explanation}</p><p className="mt-4 text-xs font-semibold uppercase text-gray-400">Possible reason</p><p className="mt-2 text-sm leading-6 text-gray-300">{result.answer.possible_reason}</p></div>
							<div><h3 className="text-xs font-semibold uppercase text-gray-400">Retrieved evidence</h3>{result.answer.evidence.length ? <ul className="mt-2 space-y-2">{result.answer.evidence.map((item, itemIndex) => <li key={`${itemIndex}-${item}`} className="border-l-2 border-cyan-300/50 pl-3 text-sm leading-6 text-gray-300">{item}</li>)}</ul> : <p className="mt-2 text-sm text-gray-400">Insufficient customer-specific information was retrieved.</p>}<p className="mt-4 text-xs font-semibold uppercase text-gray-400">Sources</p><p className="mt-2 text-sm text-gray-400">{result.answer.sources.length ? result.answer.sources.join(', ') : 'No sources'}</p></div>
						</div>
						{result.answer.suggested_actions.length > 0 && <div className="mt-4"><h3 className="text-xs font-semibold uppercase text-gray-400">Suggested actions · recommendations, not facts</h3><ol className="mt-2 list-decimal space-y-1 pl-5 text-sm leading-6 text-gray-300">{result.answer.suggested_actions.map((action, actionIndex) => <li key={`${actionIndex}-${action}`}>{action}</li>)}</ol></div>}
						{result.answer.limitations.length > 0 && <p className="mt-4 text-xs leading-5 text-gray-500">{result.answer.limitations.join(' ')}</p>}
					</article>)}
				</div>
				{conversation.length === 0 && <p className="mt-5 border-t border-white/10 pt-4 text-sm leading-6 text-gray-400">Ask about the customer profile or imported history. Answers separate stored model output from retrieved facts and recommendations.</p>}
			</section>
		</div>
	);
}