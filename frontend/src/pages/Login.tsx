import { FormEvent, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';

const API_URL = 'http://localhost:8000';

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('customer');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const notice = (location.state as { message?: string } | null)?.message;

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError('');
    try {
      const response = await fetch(`${API_URL}/api/auth/login`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password, role }) });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || 'Login failed');
      localStorage.setItem('auth_token', result.token);
      localStorage.setItem('user_role', result.role);
      localStorage.setItem('user_email', result.email);
      navigate('/app');
    } catch (loginError) {
      setError(loginError instanceof Error ? loginError.message : 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center px-6 py-12">
      <div className="grid w-full max-w-5xl overflow-hidden rounded-[2rem] border border-white/10 bg-[linear-gradient(135deg,rgba(8,14,20,0.98),rgba(11,19,27,0.9))] shadow-[0_18px_38px_rgba(2,6,23,0.45)] lg:grid-cols-[1.1fr_0.9fr]">
        <div className="hidden flex-col justify-between bg-[radial-gradient(circle_at_top_left,rgba(255,255,255,0.45),transparent_25%),linear-gradient(135deg,#7dd3fc,#67e8f9,#a5f3fc)] p-10 text-slate-950 lg:flex">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-slate-950 font-bold text-cyan-300">R</div>
              <span className="display-title text-xl font-bold">RetainIQ</span>
            </div>
            <p className="eyebrow mt-20 text-slate-700">Customer intelligence</p>
            <h2 className="display-title mt-4 text-5xl font-bold leading-tight">See risk earlier. Act with confidence.</h2>
          </div>
          <div className="space-y-3 text-sm font-medium text-slate-700">
            <div className="rounded-2xl border border-slate-900/10 bg-white/20 p-3">AI scoring that keeps teams focused on the right accounts.</div>
            <div className="rounded-2xl border border-slate-900/10 bg-white/20 p-3">Clear retention priorities for customer success and revenue teams.</div>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="w-full p-8 sm:p-12">
          <p className="eyebrow">Secure workspace</p>
          <h1 className="display-title mt-4 text-4xl font-bold text-white">Welcome back.</h1>
          <p className="mt-2 text-slate-400">Sign in to your RetainIQ workspace and continue your churn strategy with live insight.</p>

          {notice && <p className="mt-5 rounded-2xl border border-emerald-400/30 bg-emerald-400/10 p-3 text-sm text-emerald-200">{notice}</p>}

          <div className="mt-6 grid grid-cols-2 gap-2 rounded-2xl border border-white/10 bg-slate-950/70 p-1.5 sm:grid-cols-4">
            {[['admin', 'Admin'], ['analyst', 'Analyst'], ['support', 'Support'], ['customer', 'Customer']].map(([value, label]) => (
              <button
                key={value}
                type="button"
                onClick={() => setRole(value)}
                className={`rounded-xl px-2 py-2 text-xs font-medium sm:text-sm ${role === value ? 'bg-cyan-300 text-slate-950 shadow-lg shadow-cyan-500/20' : 'text-slate-400 hover:text-white'}`}
              >
                {label}
              </button>
            ))}
          </div>

          <p className="mt-2 text-xs text-slate-500">New accounts are customer-only. Email ownership is not verified.</p>

          <label className="mt-8 block text-sm text-slate-200">
            Email
            <input value={email} onChange={(event) => {
              const nextEmail = event.target.value;
              setEmail(nextEmail);
              if (nextEmail.trim().toLowerCase() === 'yug@gmail.com') setRole('admin');
              else if (role === 'admin') setRole('customer');
            }} type="email" required className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3 text-white outline-none placeholder:text-slate-500 focus:border-cyan-300" placeholder="you@company.com" />
          </label>

          <label className="mt-4 block text-sm text-slate-200">
            Password
            <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" minLength={8} maxLength={128} required className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3 text-white outline-none placeholder:text-slate-500 focus:border-cyan-300" placeholder="Enter your password" />
          </label>

          {error && <p className="mt-4 rounded-2xl border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-300">{error}</p>}

          <button type="submit" disabled={loading} className="mt-6 w-full rounded-2xl bg-cyan-300 px-4 py-3 font-semibold text-slate-950 shadow-[0_0_25px_rgba(103,232,249,0.3)] transition hover:bg-cyan-200 disabled:opacity-50">
            {loading ? 'Signing in...' : 'Sign in'}
          </button>

          <p className="mt-5 text-center text-sm text-slate-400">
            New to RetainIQ? <Link to="/register" className="font-medium text-cyan-300 hover:text-cyan-200">Create an account</Link>
          </p>
          <p className="mt-3 text-center text-sm text-slate-500">
            Need a product demo? <Link to="/request-demo" className="text-slate-300 hover:text-white">Request one</Link>
          </p>
        </form>
      </div>
    </main>
  );
}
