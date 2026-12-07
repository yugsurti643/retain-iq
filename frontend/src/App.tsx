import { Routes, Route, Link, Navigate, Outlet, useNavigate, useLocation } from 'react-router-dom';
import { LayoutDashboard, Users, FileSpreadsheet, Zap, UserCircle, History, BrainCircuit, ShieldCheck, ArrowUpRight, Sparkles } from 'lucide-react';
import { useState } from 'react';
import Dashboard from './pages/Dashboard';
import UploadData from './pages/UploadData';
import ComingSoon from './pages/ComingSoon';
import LandingPage from './pages/LandingPage';
import Customers from './pages/Customers';
import DemoRequests from './pages/DemoRequests';
import Login from './pages/Login';
import RequestDemo from './pages/RequestDemo';
import AuditLogs from './pages/AuditLogs';
import Register from './pages/Register';
import CustomerDetail from './pages/CustomerDetail';
import WorkspaceUsers from './pages/WorkspaceUsers';

function Sidebar() {
  const role = localStorage.getItem('user_role');
  const canViewCustomers = ['analyst', 'support', 'customer'].includes(role || '');
  const email = localStorage.getItem('user_email') || 'Unknown user';
  const navigate = useNavigate();
  const [profileOpen, setProfileOpen] = useState(false);

  const handleLogout = () => {
    localStorage.clear();
    navigate('/login');
  };

  const navLinkClass = 'flex items-center gap-3 rounded-2xl border border-transparent px-3 py-2.5 text-sm font-medium text-slate-300 transition hover:border-cyan-400/20 hover:bg-cyan-400/[0.04] hover:text-white';

  return (
    <aside className="w-72 shrink-0 border-r border-white/10 bg-[radial-gradient(circle_at_top_left,rgba(34,211,238,0.12),transparent_30%),linear-gradient(180deg,rgba(8,15,21,0.95),rgba(6,11,18,0.92))] p-4 lg:sticky lg:top-0 lg:h-screen">
      <div className="mb-6 flex items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.02] px-3 py-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-cyan-300 to-cyan-500 font-bold text-slate-950 shadow-lg shadow-cyan-500/25">R</div>
        <div>
          <div className="display-title text-xl font-semibold text-white">Retain<span className="text-cyan-300">IQ</span></div>
          <div className="text-[10px] uppercase tracking-[0.24em] text-slate-400">Customer intelligence</div>
        </div>
      </div>

      <nav className="space-y-2">
        <Link to="/app" className={navLinkClass}>
          <LayoutDashboard size={18} className="text-cyan-300" /> Dashboard
        </Link>
        {canViewCustomers && <Link to="/app/customers" className={navLinkClass}>
          <Users size={18} className="text-cyan-300" /> Customers
        </Link>}
        {canViewCustomers && <Link to="/app/upload" className={navLinkClass}><FileSpreadsheet size={18} className="text-cyan-300" /> Upload Data</Link>}
        {role === 'customer' && <Link to="/app/customers" className={navLinkClass}>
          <BrainCircuit size={18} className="text-cyan-300" /> AI Analysis
        </Link>}
        {role === 'customer' && <Link to="/app/activity" className={navLinkClass}>
          <History size={18} className="text-cyan-300" /> My History
        </Link>}
      </nav>

      {role === 'admin' && (
        <div className="mt-8 space-y-2">
          <div className="mb-2 px-3 text-[10px] font-semibold uppercase tracking-[0.26em] text-slate-500">Admin</div>
          <Link to="/app/demo-requests" className={navLinkClass}>
            <Users size={18} className="text-cyan-300" /> Demo Requests
          </Link>
          <Link to="/app/workspace-users" className={navLinkClass}>
            <UserCircle size={18} className="text-cyan-300" /> Workspace Access
          </Link>
          <Link to="/app/audit-logs" className={navLinkClass}>
            <FileSpreadsheet size={18} className="text-cyan-300" /> Access History
          </Link>
        </div>
      )}

      <div className="relative mt-8 border-t border-white/10 pt-4">
        {profileOpen && <div className="absolute bottom-16 left-0 right-0 rounded-2xl border border-white/10 bg-slate-900/95 p-3 shadow-2xl shadow-slate-950/40">
          <p className="truncate text-sm font-medium text-white">{email}</p>
          <p className="mt-1 text-[10px] uppercase tracking-[0.22em] text-cyan-300">{role}</p>
          <Link to={role === 'admin' ? '/app/audit-logs' : '/app/activity'} onClick={() => setProfileOpen(false)} className="mt-3 block text-sm text-slate-300 hover:text-white">{role === 'admin' ? 'View all activity' : role === 'customer' ? 'My AI history' : 'View my activity'}</Link>
        </div>}
        <button onClick={() => setProfileOpen((open) => !open)} className="flex w-full items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.02] px-2 py-2.5 text-left text-slate-300 transition hover:border-cyan-400/30 hover:bg-cyan-400/[0.04] hover:text-white" aria-label="Open profile menu">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-400/12 text-cyan-300"><UserCircle size={22} /></div>
          <span className="min-w-0 flex-1">
            <span className="block truncate text-sm font-medium text-white">{email}</span>
            <span className="block text-[10px] uppercase tracking-[0.2em] text-slate-500">{role}</span>
          </span>
        </button>
      </div>

      {role !== 'admin' && role !== 'customer' && <div className="mt-8 space-y-2">
        <div className="mb-2 px-3 text-[10px] font-semibold uppercase tracking-[0.26em] text-slate-500">Beta modules</div>
        <Link to="/app/marketing" className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.02] px-3 py-2.5 text-sm font-medium text-slate-400 transition hover:border-amber-300/30 hover:bg-amber-300/[0.04] hover:text-white group">
          <Zap size={18} className="text-amber-300 transition-colors" /> Marketing Intel
        </Link>
      </div>}

      <div className="mt-auto pt-4">
        <button onClick={handleLogout} className="w-full flex items-center justify-center gap-2 rounded-2xl border border-white/10 bg-white/[0.02] px-3 py-2.5 font-medium text-slate-200 transition hover:border-cyan-400/30 hover:bg-cyan-400/[0.05] hover:text-white">
          Log Out
        </button>
      </div>
    </aside>
  );
}

const ProtectedApp = () => {
  const token = localStorage.getItem('auth_token');
  const location = useLocation();
  const pageMap: Record<string, string> = {
    '/app': 'Dashboard',
    '/app/customers': 'Customer portfolio',
    '/app/upload': 'Upload data',
    '/app/activity': 'My AI history',
    '/app/demo-requests': 'Demo requests',
    '/app/workspace-users': 'Workspace access',
    '/app/audit-logs': 'Audit logs',
    '/app/marketing': 'Marketing intelligence',
  };

  const pageTitle = pageMap[location.pathname] || 'Overview';

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="flex min-h-screen bg-transparent">
      <Sidebar />
      <main className="min-w-0 flex-1 overflow-y-auto p-5 sm:p-8 lg:p-10">
        <header className="mb-7 flex flex-col gap-4 rounded-[1.75rem] border border-white/10 bg-[linear-gradient(135deg,rgba(12,19,26,0.95),rgba(9,14,20,0.88))] px-4 py-4 shadow-[0_12px_28px_rgba(2,6,23,0.18)] sm:flex-row sm:items-center sm:justify-between sm:px-5">
          <div>
            <p className="text-[10px] uppercase tracking-[0.24em] text-cyan-300">RetainIQ workspace</p>
            <h1 className="display-title mt-1 text-2xl font-semibold text-white sm:text-3xl">{pageTitle}</h1>
          </div>

          <div className="flex items-center gap-2 text-sm text-slate-300">
            <span className="inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-2.5 py-1.5 text-[10px] uppercase tracking-[0.18em] text-emerald-200">
              <ShieldCheck size={12} /> System healthy
            </span>
            <button className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-2 text-sm text-white transition hover:border-cyan-400/40 hover:bg-cyan-400/10">
              <Sparkles size={14} className="text-cyan-300" /> New insight <ArrowUpRight size={14} />
            </button>
          </div>
        </header>
        <Outlet />
      </main>
    </div>
  );
};

const CustomerDataAccess = () => {
  const role = localStorage.getItem('user_role');
  if (!['analyst', 'support', 'customer'].includes(role || '')) return <Navigate to="/app" replace />;
  return <Outlet />;
};

const AdminOnly = () => {
  if (localStorage.getItem('user_role') !== 'admin') return <Navigate to="/app" replace />;
  return <Outlet />;
};

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/pricing" element={<ComingSoon title="Pricing" />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/request-demo" element={<RequestDemo />} />
      <Route path="/app" element={<ProtectedApp />}>
        <Route index element={<Dashboard />} />
        <Route path="activity" element={<AuditLogs />} />
        <Route element={<CustomerDataAccess />}>
          <Route path="customers" element={<Customers />} />
          <Route path="customers/:customerId" element={<CustomerDetail />} />
          <Route path="upload" element={<UploadData />} />
        </Route>
        <Route element={<AdminOnly />}>
          <Route path="demo-requests" element={<DemoRequests />} />
          <Route path="workspace-users" element={<WorkspaceUsers />} />
          <Route path="audit-logs" element={<AuditLogs />} />
        </Route>
        <Route path="marketing" element={<ComingSoon title="Marketing Intelligence" />} />
      </Route>
    </Routes>
  );
}
