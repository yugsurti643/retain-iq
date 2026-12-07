import { FormEvent, useEffect, useState } from 'react';

type WorkspaceUser = { id: number; email: string; role: string };

const API_URL = 'http://localhost:8000';
const headers = () => ({
	Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}`,
	'Content-Type': 'application/json',
});

export default function WorkspaceUsers() {
	const [users, setUsers] = useState<WorkspaceUser[]>([]);
	const [email, setEmail] = useState('');
	const [password, setPassword] = useState('');
	const [role, setRole] = useState('analyst');
	const [error, setError] = useState('');
	const [message, setMessage] = useState('');
	const [loading, setLoading] = useState(false);

	const loadUsers = () => fetch(`${API_URL}/api/workspace/users`, { headers: headers() })
		.then(async (response) => {
			const result = await response.json();
			if (!response.ok) throw new Error(result.detail || 'Could not load workspace users');
			setUsers(result);
		})
		.catch((loadError: Error) => setError(loadError.message));

	useEffect(() => { void loadUsers(); }, []);

	const createUser = async (event: FormEvent) => {
		event.preventDefault();
		setLoading(true);
		setError('');
		setMessage('');
		try {
			const response = await fetch(`${API_URL}/api/workspace/users`, {
				method: 'POST',
				headers: headers(),
				body: JSON.stringify({ email, password, role }),
			});
			const result = await response.json();
			if (!response.ok) throw new Error(result.detail || 'Could not provision account');
			setUsers((current) => [...current.filter((account) => account.id !== result.id), result].sort((left, right) => left.email.localeCompare(right.email)));
			setEmail('');
			setPassword('');
			setMessage(`Created ${result.role} access for ${result.email}.`);
		} catch (createError) {
			setError(createError instanceof Error ? createError.message : 'Could not provision account');
		} finally {
			setLoading(false);
		}
	};

	return <div className="max-w-5xl">
		<p className="eyebrow">Workspace administration</p>
		<h1 className="display-title mt-2 text-3xl font-bold text-white">Workspace access</h1>
		<p className="mt-2 text-sm text-gray-400">Accounts created here are limited to this workspace. Public registration cannot grant analyst or support access.</p>
		<form onSubmit={createUser} className="glass-panel mt-7 grid gap-4 p-6 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_180px_auto] lg:items-end">
			<label className="block text-sm text-gray-300">Email<input type="email" autoComplete="off" required value={email} onChange={(event) => setEmail(event.target.value)} className="mt-2 w-full rounded-lg border border-gray-700 bg-gray-900 px-3 py-2.5 text-white outline-none focus:border-cyan-400" /></label>
			<label className="block text-sm text-gray-300">Temporary password<input type="password" minLength={8} maxLength={128} autoComplete="new-password" required value={password} onChange={(event) => setPassword(event.target.value)} className="mt-2 w-full rounded-lg border border-gray-700 bg-gray-900 px-3 py-2.5 text-white outline-none focus:border-cyan-400" /></label>
			<label className="block text-sm text-gray-300">Role<select value={role} onChange={(event) => setRole(event.target.value)} className="mt-2 w-full rounded-lg border border-gray-700 bg-gray-900 px-3 py-2.5 text-white outline-none focus:border-cyan-400"><option value="analyst">Analyst</option><option value="support">Support</option></select></label>
			<button type="submit" disabled={loading} className="rounded-lg bg-cyan-300 px-4 py-2.5 font-semibold text-slate-950 hover:bg-cyan-200 disabled:opacity-50">{loading ? 'Creating…' : 'Create account'}</button>
		</form>
		{error && <p role="alert" className="mt-4 rounded-lg border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-300">{error}</p>}
		{message && <p className="mt-4 rounded-lg border border-emerald-500/40 bg-emerald-500/10 p-3 text-sm text-emerald-300">{message}</p>}
		<section className="mt-8" aria-labelledby="workspace-users-heading"><h2 id="workspace-users-heading" className="display-title text-xl font-bold text-white">Workspace accounts</h2><div className="mt-4 overflow-x-auto rounded-lg border border-gray-800 bg-panel/70"><table className="w-full min-w-[500px] text-left text-sm"><thead className="border-b border-gray-800 text-gray-400"><tr><th className="px-5 py-3">Account</th><th className="px-5 py-3">Role</th></tr></thead><tbody>{users.map((account) => <tr key={account.id} className="border-b border-gray-800/70 text-gray-200 last:border-0"><td className="px-5 py-3">{account.email}</td><td className="px-5 py-3 font-medium text-cyan-200">{account.role.toUpperCase()}</td></tr>)}</tbody></table>{users.length === 0 && <p className="p-8 text-center text-gray-500">No workspace accounts found.</p>}</div></section>
	</div>;
}