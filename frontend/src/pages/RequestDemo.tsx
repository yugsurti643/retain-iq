import { FormEvent, useState } from 'react';
import { Link } from 'react-router-dom';

export default function RequestDemo() {
	const [email, setEmail] = useState('');
	const [message, setMessage] = useState('');
	const [error, setError] = useState('');
	const submit = async (event: FormEvent) => {
		event.preventDefault(); setMessage(''); setError('');
		try {
			const response = await fetch('http://localhost:8000/api/demo-requests', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email }) });
			const result = await response.json(); if (!response.ok) throw new Error(result.detail || 'Request failed');
			setMessage(`Request received. Reference #${result.id}.`); setEmail('');
		} catch (requestError) { setError(requestError instanceof Error ? requestError.message : 'Request failed'); }
	};
	return <main className="flex min-h-screen items-center justify-center px-6"><form onSubmit={submit} className="w-full max-w-md rounded-2xl border border-gray-800 bg-panel/80 p-8 shadow-xl"><p className="text-sm font-semibold uppercase tracking-[0.25em] text-cyan-400">RetainIQ</p><h1 className="mt-4 text-3xl font-semibold text-white">Request a demo</h1><p className="mt-2 text-gray-400">Send your email and an admin will review your request.</p><label className="mt-8 block text-sm text-gray-300">Work email<input value={email} onChange={(event) => setEmail(event.target.value)} type="email" required className="mt-2 w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-3 text-white outline-none focus:border-cyan-400" /></label>{error && <p className="mt-4 text-sm text-red-300">{error}</p>}{message && <p className="mt-4 text-sm text-emerald-300">{message}</p>}<button className="mt-6 w-full rounded-lg bg-cyan-500 px-4 py-3 font-semibold text-slate-950 hover:bg-cyan-400">Send request</button><Link to="/login" className="mt-5 block text-center text-sm text-gray-400 hover:text-white">Back to login</Link></form></main>;
}