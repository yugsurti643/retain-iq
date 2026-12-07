import { FormEvent, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

const API_URL = 'http://localhost:8000';

export default function Register() {
	const navigate = useNavigate();
	const [email, setEmail] = useState('');
	const [password, setPassword] = useState('');
	const [confirmation, setConfirmation] = useState('');
	const [error, setError] = useState('');
	const [loading, setLoading] = useState(false);

	const submit = async (event: FormEvent) => {
		event.preventDefault(); setError('');
		if (password.length < 8) { setError('Use at least 8 characters for your password.'); return; }
		if (password !== confirmation) { setError('Passwords do not match.'); return; }
		setLoading(true);
		try {
			const response = await fetch(`${API_URL}/api/auth/register`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password, role: 'customer' }) });
			const result = await response.json();
			if (!response.ok) throw new Error(result.detail || 'Could not create account');
			navigate('/login', { state: { message: 'Account created. Sign in with your new password.' } });
		} catch (registerError) { setError(registerError instanceof Error ? registerError.message : 'Could not create account'); } finally { setLoading(false); }
	};

	return (
		<main className="flex min-h-screen items-center justify-center px-6 py-12">
			<div className="w-full max-w-lg rounded-[2rem] border border-white/10 bg-[linear-gradient(135deg,rgba(8,14,20,0.98),rgba(11,19,27,0.9))] p-8 shadow-[0_30px_80px_rgba(2,6,23,0.75)] sm:p-10">
				<div className="flex items-center gap-3">
					<div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-cyan-300 to-cyan-500 font-bold text-slate-950">R</div>
					<div>
						<div className="display-title text-xl font-bold text-white">Retain<span className="text-cyan-300">IQ</span></div>
						<div className="text-[10px] uppercase tracking-[0.24em] text-slate-400">Start with confidence</div>
					</div>
				</div>

				<p className="eyebrow mt-8">Create account</p>
				<h1 className="display-title mt-4 text-4xl font-bold text-white">Get started.</h1>
				<p className="mt-2 text-slate-400">Use any valid email. Your password will be used for future sign-ins.</p>

				<form onSubmit={submit} className="mt-8">
					<label className="mt-0 block text-sm text-slate-200">
						Email address
						<input value={email} onChange={(event) => setEmail(event.target.value)} type="email" autoComplete="email" required placeholder="you@company.com" className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3 text-white outline-none placeholder:text-slate-500 focus:border-cyan-300" />
					</label>

					<label className="mt-4 block text-sm text-slate-200">
						Password
						<input value={password} onChange={(event) => setPassword(event.target.value)} type="password" autoComplete="new-password" required placeholder="At least 8 characters" className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3 text-white outline-none placeholder:text-slate-500 focus:border-cyan-300" />
					</label>

					<label className="mt-4 block text-sm text-slate-200">
						Confirm password
						<input value={confirmation} onChange={(event) => setConfirmation(event.target.value)} type="password" autoComplete="new-password" required className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3 text-white outline-none focus:border-cyan-300" />
					</label>

					{error && <p className="mt-4 rounded-2xl border border-red-400/30 bg-red-400/10 p-3 text-sm text-red-200">{error}</p>}

					<button type="submit" disabled={loading} className="mt-6 w-full rounded-2xl bg-cyan-300 px-4 py-3 font-semibold text-slate-950 shadow-[0_0_25px_rgba(103,232,249,0.3)] transition hover:bg-cyan-200 disabled:opacity-50">
						{loading ? 'Creating account...' : 'Create customer account'}
					</button>

					<p className="mt-6 text-center text-sm text-slate-400">
						Already registered? <Link to="/login" className="font-medium text-cyan-300 hover:text-cyan-200">Sign in</Link>
					</p>
				</form>
			</div>
		</main>
	);
}