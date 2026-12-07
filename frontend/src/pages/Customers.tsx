import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BrainCircuit, Search, Filter, Trash2 } from 'lucide-react';

type Customer = {
  customer_id: string;
  tenure: number;
  monthly_charges: number;
  total_charges: number;
  contract: string;
  churn_probability: number;
  risk_level: string;
};

const API_URL = 'http://localhost:8000';

const riskStyles: Record<string, string> = {
  HIGH: 'border-red-400/30 bg-red-500/10 text-red-200',
  MEDIUM: 'border-amber-400/30 bg-amber-500/10 text-amber-200',
  LOW: 'border-emerald-400/30 bg-emerald-500/10 text-emerald-200',
};

export default function Customers() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [search, setSearch] = useState('');
  const [risk, setRisk] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const isAdmin = localStorage.getItem('user_role') === 'admin';

  const removeCustomer = async (customerId: string) => {
    if (!window.confirm(`Remove ${customerId}?`)) return;
    const response = await fetch(`${API_URL}/api/customers/${encodeURIComponent(customerId)}`, { method: 'DELETE', headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` } });
    if (!response.ok) { setError('Could not remove customer'); return; }
    setCustomers((current) => current.filter((customer) => customer.customer_id !== customerId));
  };

  const clearAll = async () => {
    if (!window.confirm('Remove all uploaded customer data? This cannot be undone.')) return;
    const response = await fetch(`${API_URL}/api/customers`, { method: 'DELETE', headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` } });
    if (!response.ok) { setError('Could not clear customer data'); return; }
    setCustomers([]);
    setMessage('All customer data has been cleared.');
  };

  useEffect(() => {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (risk) params.set('risk', risk);

    fetch(`${API_URL}/api/customers?${params}`, { headers: { Authorization: `Bearer ${localStorage.getItem('auth_token') || ''}` } })
      .then((response) => {
        if (!response.ok) throw new Error('Could not load customers');
        return response.json();
      })
      .then(setCustomers)
      .catch((loadError: Error) => setError(loadError.message));
  }, [search, risk]);

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="eyebrow">Portfolio</p>
          <h1 className="display-title mt-3 text-3xl text-white">Customers</h1>
          <p className="mt-2 text-slate-400">Review churn results, then open AI Analysis for any customer.</p>
        </div>

        <div className="flex flex-wrap gap-3">
          <label className="flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.02] px-3 py-2 text-sm text-slate-300">
            <Search size={15} className="text-cyan-300" />
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search customer ID" className="w-40 bg-transparent text-white outline-none placeholder:text-slate-500" />
          </label>

          <label className="flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.02] px-3 py-2 text-sm text-slate-300">
            <Filter size={15} className="text-cyan-300" />
            <select value={risk} onChange={(event) => setRisk(event.target.value)} className="bg-transparent text-white outline-none">
              <option value="" className="bg-slate-900">All risk levels</option>
              <option value="HIGH" className="bg-slate-900">High</option>
              <option value="MEDIUM" className="bg-slate-900">Medium</option>
              <option value="LOW" className="bg-slate-900">Low</option>
            </select>
          </label>

          {isAdmin && (
            <button onClick={clearAll} className="rounded-full border border-red-500/40 bg-red-500/10 px-3 py-2 text-sm text-red-200 transition hover:bg-red-500/15">Clear all data</button>
          )}
        </div>
      </div>

      {error && <p className="mt-6 rounded-2xl border border-red-500/40 bg-red-500/10 p-4 text-red-300">{error}</p>}
      {message && <p className="mt-6 rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-emerald-300">{message}</p>}

      <div className="mt-8 overflow-hidden rounded-[2rem] border border-white/10 bg-white/[0.02] shadow-[0_18px_35px_rgba(2,6,23,0.18)]">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[850px] text-left text-sm">
            <thead className="border-b border-white/10 bg-slate-950/40 text-slate-400">
              <tr>
                {['Customer', 'Contract', 'Tenure', 'Monthly charges', 'Churn probability', 'Risk', ''].map((heading) => (
                  <th key={heading} className="px-5 py-4 font-medium">{heading}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {customers.map((customer) => (
                <tr key={customer.customer_id} className="border-b border-white/5 text-slate-200 last:border-0">
                  <td className="px-5 py-4 font-medium text-white">
                    <Link to={`/app/customers/${encodeURIComponent(customer.customer_id)}`} className="hover:text-cyan-300">{customer.customer_id}</Link>
                  </td>
                  <td className="px-5 py-4">{customer.contract}</td>
                  <td className="px-5 py-4">{customer.tenure} mo</td>
                  <td className="px-5 py-4">${customer.monthly_charges.toFixed(2)}</td>
                  <td className="px-5 py-4">{(customer.churn_probability * 100).toFixed(1)}%</td>
                  <td className="px-5 py-4">
                    <span className={`inline-flex rounded-full border px-2.5 py-1 text-xs font-medium ${riskStyles[customer.risk_level] || 'border-white/10 bg-white/[0.02] text-slate-200'}`}>
                      {customer.risk_level}
                    </span>
                  </td>
                  <td className="px-5 py-4">
                    <div className="flex justify-end gap-2">
                      <Link to={`/app/customers/${encodeURIComponent(customer.customer_id)}`} className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.02] px-3 py-1.5 text-xs text-slate-200 transition hover:border-cyan-400/40 hover:text-cyan-200">
                        <BrainCircuit size={14} /> AI
                      </Link>
                      <button onClick={() => removeCustomer(customer.customer_id)} className="inline-flex items-center gap-2 rounded-full border border-red-500/30 bg-red-500/10 px-3 py-1.5 text-xs text-red-200 transition hover:bg-red-500/15">
                        <Trash2 size={14} /> Remove
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {customers.length === 0 && (
          <div className="px-6 py-10 text-center text-slate-400">
            No customer data matches the current filters. Upload a CSV or adjust your filters.
          </div>
        )}
      </div>
    </div>
  );
}
