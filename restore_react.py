import os

def write(filepath, content):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

write("frontend/src/pages/Dashboard.tsx", """
import { Users, AlertTriangle, TrendingDown, Activity } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';

const mockData = [
  { name: 'Jan', value: 400 },
  { name: 'Feb', value: 300 },
  { name: 'Mar', value: 550 },
  { name: 'Apr', value: 450 },
  { name: 'May', value: 700 },
];

const churnData = [
  { name: 'Low Risk', value: 65, color: '#10b981' },
  { name: 'Medium Risk', value: 20, color: '#f59e0b' },
  { name: 'High Risk', value: 15, color: '#ef4444' },
];

function StatCard({ title, value, icon: Icon, trend }: any) {
  return (
    <div className="glass-panel p-6 text-white">
      <div className="flex justify-between items-start mb-4">
        <div className="p-3 rounded-xl bg-gray-800/50">
          <Icon className="text-gray-300" size={24} />
        </div>
        <span className="text-sm font-medium text-success bg-success/10 px-2.5 py-1 rounded-full">{trend}</span>
      </div>
      <div>
        <p className="text-gray-400 text-sm font-medium mb-1">{title}</p>
        <h3 className="text-3xl font-bold tracking-tight">{value}</h3>
      </div>
    </div>
  );
}

export default function Dashboard() {
  return (
    <div className="animate-in fade-in duration-500 text-white">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold mb-2">Overview</h1>
          <p className="text-gray-400">AI-powered customer retention insights.</p>
        </div>
        <div className="flex gap-3">
          <button className="px-4 py-2 bg-panel border border-gray-700 rounded-lg hover:bg-gray-800 transition-colors text-sm font-medium">Export Report</button>
          <button className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors text-sm font-medium">Run Inference</button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8 text-white">
        <StatCard title="Total Customers" value="12,540" icon={Users} trend="+5.2%" />
        <StatCard title="High Risk Customers" value="1,284" icon={AlertTriangle} trend="-2.4%" />
        <StatCard title="Predicted Churn Rate" value="18.6%" icon={TrendingDown} trend="-1.1%" />
        <StatCard title="Avg. Churn Probability" value="32.4%" icon={Activity} trend="+0.5%" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="glass-panel p-6 h-96">
          <h3 className="text-lg font-semibold mb-6">Churn Risk Distribution</h3>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={churnData} innerRadius={80} outerRadius={120} paddingAngle={5} dataKey="value">
                  {churnData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#15151e', borderColor: '#333', borderRadius: '8px' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        <div className="glass-panel p-6 h-96">
          <h3 className="text-lg font-semibold mb-6">Churn Probability Trend</h3>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={mockData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" vertical={false} />
                <XAxis dataKey="name" stroke="#666" tickLine={false} axisLine={false} />
                <YAxis stroke="#666" tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#15151e', borderColor: '#333', borderRadius: '8px' }} />
                <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={3} dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
""")

write("frontend/src/pages/ComingSoon.tsx", """
import { Sparkles } from 'lucide-react';

export default function ComingSoon({ title }: { title: string }) {
  return (
    <div className="flex flex-col items-center justify-center h-[70vh] animate-in fade-in duration-500 text-white">
      <div className="w-20 h-20 bg-gray-800/50 rounded-2xl flex items-center justify-center mb-6 ring-1 ring-gray-700/50 shadow-xl">
        <Sparkles className="text-accent" size={32} />
      </div>
      <h2 className="text-3xl font-bold mb-4">{title}</h2>
      <p className="text-gray-400 max-w-md text-center mb-8">
        This module is currently in development. Our team is building advanced AI capabilities for this area.
      </p>
      <div className="px-4 py-2 bg-primary/10 text-primary border border-primary/20 rounded-full text-sm font-medium">
        Coming in Q4
      </div>
    </div>
  );
}
""")

write("frontend/src/pages/Customers.tsx", """
import { useState } from 'react';
import { Search, Filter, Download, MoreVertical, ShieldAlert, CheckCircle, AlertTriangle } from 'lucide-react';

const MOCK_CUSTOMERS = [
  { id: 'CUST-8492', tenure: 4, monthly: 85.50, contract: 'Month-to-month', probability: 82, risk: 'HIGH', updated: '2h ago' },
  { id: 'CUST-1029', tenure: 24, monthly: 45.00, contract: 'One year', probability: 45, risk: 'MEDIUM', updated: '5h ago' },
  { id: 'CUST-3921', tenure: 72, monthly: 110.20, contract: 'Two year', probability: 12, risk: 'LOW', updated: '1d ago' },
  { id: 'CUST-5510', tenure: 1, monthly: 70.00, contract: 'Month-to-month', probability: 91, risk: 'HIGH', updated: '1d ago' },
  { id: 'CUST-8820', tenure: 12, monthly: 55.40, contract: 'One year', probability: 28, risk: 'LOW', updated: '2d ago' },
  { id: 'CUST-9921', tenure: 48, monthly: 95.10, contract: 'Two year', probability: 18, risk: 'LOW', updated: '2d ago' },
  { id: 'CUST-1120', tenure: 8, monthly: 60.00, contract: 'Month-to-month', probability: 65, risk: 'MEDIUM', updated: '3d ago' },
];

export default function Customers() {
  const [searchTerm, setSearchTerm] = useState('');

  const getRiskBadge = (risk: string) => {
    switch (risk) {
      case 'HIGH':
        return <span className="flex items-center gap-1.5 px-2.5 py-1 bg-danger/10 text-danger border border-danger/20 rounded-full text-xs font-medium"><ShieldAlert size={14} /> High Risk</span>;
      case 'MEDIUM':
        return <span className="flex items-center gap-1.5 px-2.5 py-1 bg-warning/10 text-warning border border-warning/20 rounded-full text-xs font-medium"><AlertTriangle size={14} /> Medium Risk</span>;
      default:
        return <span className="flex items-center gap-1.5 px-2.5 py-1 bg-success/10 text-success border border-success/20 rounded-full text-xs font-medium"><CheckCircle size={14} /> Low Risk</span>;
    }
  };

  return (
    <div className="animate-in fade-in duration-500 text-white">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold mb-2">Customer Intelligence</h1>
          <p className="text-gray-400">View and analyze predicted churn risk across your customer base.</p>
        </div>
        <div className="flex gap-3">
          <button className="flex items-center gap-2 px-4 py-2 bg-panel border border-gray-700 rounded-lg hover:bg-gray-800 transition-colors text-sm font-medium">
            <Download size={16} /> Export CSV
          </button>
        </div>
      </div>

      <div className="glass-panel overflow-hidden">
        {/* Toolbar */}
        <div className="p-4 border-b border-gray-800 flex flex-col sm:flex-row justify-between gap-4 bg-gray-900/30">
          <div className="relative w-full sm:w-96">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" size={18} />
            <input 
              type="text" 
              placeholder="Search by Customer ID..." 
              className="w-full bg-gray-950 border border-gray-700 rounded-lg pl-10 pr-4 py-2 text-sm focus:outline-none focus:border-primary transition-colors text-white placeholder:text-gray-600"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <button className="flex items-center gap-2 px-4 py-2 bg-gray-950 border border-gray-700 rounded-lg hover:bg-gray-800 transition-colors text-sm font-medium">
            <Filter size={16} /> Filters
          </button>
        </div>

        {/* Table */}
        <div className="overflow-x-auto w-full">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-gray-900/50 text-xs uppercase tracking-wider text-gray-500 border-b border-gray-800">
                <th className="px-6 py-4 font-semibold">Customer ID</th>
                <th className="px-6 py-4 font-semibold">Tenure</th>
                <th className="px-6 py-4 font-semibold">Monthly</th>
                <th className="px-6 py-4 font-semibold">Contract</th>
                <th className="px-6 py-4 font-semibold">Probability</th>
                <th className="px-6 py-4 font-semibold">Risk Level</th>
                <th className="px-6 py-4 font-semibold">Last Updated</th>
                <th className="px-6 py-4 font-semibold text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800/50 text-sm">
              {MOCK_CUSTOMERS.filter(c => c.id.toLowerCase().includes(searchTerm.toLowerCase())).map((customer, idx) => (
                <tr key={idx} className="hover:bg-gray-800/20 transition-colors group">
                  <td className="px-6 py-4 font-medium text-gray-200">{customer.id}</td>
                  <td className="px-6 py-4 text-gray-400">{customer.tenure} mos</td>
                  <td className="px-6 py-4 text-gray-400">${customer.monthly.toFixed(2)}</td>
                  <td className="px-6 py-4 text-gray-400">{customer.contract}</td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <span className="font-medium">{customer.probability}%</span>
                      <div className="w-16 h-1.5 bg-gray-800 rounded-full overflow-hidden">
                        <div 
                           className={`h-full rounded-full ${customer.probability > 70 ? 'bg-danger' : customer.probability > 30 ? 'bg-warning' : 'bg-success'}`} 
                           style={{ width: `${customer.probability}%` }}
                        />
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4">{getRiskBadge(customer.risk)}</td>
                  <td className="px-6 py-4 text-gray-500 text-xs">{customer.updated}</td>
                  <td className="px-6 py-4 text-right">
                    <button className="p-1 rounded hover:bg-gray-700 text-gray-500 hover:text-white transition-colors">
                      <MoreVertical size={18} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
""")

write("frontend/src/pages/DemoRequests.tsx", """
import { useState, useEffect } from 'react';
import { Calendar, CheckCircle2, Clock } from 'lucide-react';

export default function DemoRequests() {
  const [requests, setRequests] = useState<any[]>([]);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/demo-requests')
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data)) {
          setRequests(data);
        } else {
          setRequests([]);
        }
      })
      .catch(err => {
        setRequests([]);
      });
  }, []);

  const handleAccept = async (id: number) => {
    await fetch(`http://127.0.0.1:8000/api/demo-requests/${id}/accept`, { method: 'PUT' });
    setRequests(Array.isArray(requests) ? requests.map(req => req.id === id ? { ...req, status: 'ACCEPTED' } : req) : []);
  };

  return (
    <div className="animate-in fade-in duration-500 text-white">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Demo Requests</h1>
        <p className="text-gray-400">View and accept product demo requests from potential customers.</p>
      </div>

      <div className="glass-panel overflow-hidden">
        {!Array.isArray(requests) || requests.length === 0 ? (
          <div className="p-12 text-center text-gray-500">
            <Calendar className="mx-auto mb-4 opacity-50" size={48} />
            <p className="text-lg">No demo requests yet.</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-800/50">
            {requests.map((req) => (
              <div key={req.id} className="p-6 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 hover:bg-gray-800/20 transition-colors">
                <div>
                  <div className="flex items-center gap-3 mb-1">
                    <h3 className="font-semibold text-lg">{req.email}</h3>
                    {req.status === 'PENDING' ? (
                      <span className="flex items-center gap-1.5 px-2.5 py-1 bg-warning/10 text-warning rounded-full text-xs font-medium"><Clock size={14} /> Pending</span>
                    ) : (
                      <span className="flex items-center gap-1.5 px-2.5 py-1 bg-success/10 text-success rounded-full text-xs font-medium"><CheckCircle2 size={14} /> Accepted</span>
                    )}
                  </div>
                </div>
                {req.status === 'PENDING' && (
                  <button onClick={() => handleAccept(req.id)} className="px-4 py-2 bg-success text-white rounded-md text-sm font-medium hover:bg-success/90 transition-colors flex items-center gap-2">
                    <CheckCircle2 size={16} /> Accept Demo
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
""")

write("frontend/src/pages/LandingPage.tsx", """
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Activity, ShieldCheck, Zap, CheckCircle2 } from 'lucide-react';

export default function LandingPage() {
  const [demoRequested, setDemoRequested] = useState(false);

  const handleDemo = async () => {
    const email = window.prompt("Enter your work email to book a demo:");
    if (!email) return;

    try {
      await fetch('http://127.0.0.1:8000/api/demo-requests', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email })
      });
      setDemoRequested(true);
      setTimeout(() => setDemoRequested(false), 3000);
    } catch (e) {
      alert("Failed to submit request. Is the backend running?");
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-gray-900 via-background to-background text-center px-4">
      <nav className="w-full max-w-6xl py-6 flex justify-between items-center z-10">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-accent flex items-center justify-center font-bold text-white shadow-lg shadow-primary/20">R</div>
          <span className="text-xl font-bold tracking-tight text-white">RetainIQ</span>
        </div>
        <Link to="/login" className="px-5 py-2.5 rounded-full bg-white text-black font-medium hover:bg-gray-200 transition-colors">
          Log In
        </Link>
      </nav>

      <main className="flex-1 flex flex-col items-center justify-center max-w-4xl z-10 py-20">
        <div className="inline-block px-4 py-1.5 rounded-full border border-gray-800 bg-gray-900/50 text-sm font-medium text-gray-300 mb-8 backdrop-blur-sm">
          ✨ Introducing RetainIQ AI Engine
        </div>
        <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-8 leading-tight text-white">
          Predict Churn Before <br /> <span className="bg-clip-text text-transparent bg-gradient-to-r from-primary to-accent">Customers Leave.</span>
        </h1>
        <p className="text-xl text-gray-400 mb-12 max-w-2xl leading-relaxed">
          RetainIQ uses machine learning to identify customers at risk of churn and transform customer data into actionable retention intelligence.
        </p>
        <div className="flex flex-col sm:flex-row gap-4">
          <Link to="/login" className="px-8 py-4 rounded-full bg-gradient-to-r from-primary to-accent text-white font-medium hover:opacity-90 transition-opacity flex items-center justify-center gap-2 shadow-lg shadow-primary/25">
            Get Started <ArrowRight size={18} />
          </Link>
          <button onClick={handleDemo} className="px-8 py-4 rounded-full bg-panel border border-gray-700 text-white font-medium hover:bg-gray-800 transition-colors">
            {demoRequested ? (
              <span className="flex items-center gap-2 text-success"><CheckCircle2 size={18} /> Demo Requested!</span>
            ) : (
              "Book Demo"
            )}
          </button>
        </div>

        <div className="mt-24 grid grid-cols-1 md:grid-cols-3 gap-8 text-left w-full text-white">
          <div className="glass-panel p-6">
            <Activity className="text-primary mb-4" size={32} />
            <h3 className="text-lg font-semibold mb-2">AI-Powered Retention</h3>
            <p className="text-gray-400 text-sm">Advanced ML models analyze behavioral patterns to predict churn probability with high accuracy.</p>
          </div>
          <div className="glass-panel p-6">
            <Zap className="text-accent mb-4" size={32} />
            <h3 className="text-lg font-semibold mb-2">Actionable Intelligence</h3>
            <p className="text-gray-400 text-sm">Transform raw product usage and billing data into targeted retention strategies automatically.</p>
          </div>
          <div className="glass-panel p-6">
            <ShieldCheck className="text-success mb-4" size={32} />
            <h3 className="text-lg font-semibold mb-2">Enterprise Ready</h3>
            <p className="text-gray-400 text-sm">Secure, scalable, and built for modern data-driven performance and growth teams.</p>
          </div>
        </div>
      </main>
    </div>
  );
}
""")

write("frontend/src/pages/Login.tsx", """
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Activity, Mail, Lock, LogIn, UserPlus } from 'lucide-react';

export default function Login() {
  const navigate = useNavigate();
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('customer');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const url = isLogin ? 'http://127.0.0.1:8000/api/auth/login' : 'http://127.0.0.1:8000/api/auth/register';
    
    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, role: isLogin ? undefined : role }) 
      });
      
      const data = await res.json();
      
      if (!res.ok) {
        throw new Error(data.detail || 'Authentication failed');
      }

      if (isLogin) {
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user_role', data.role);
        localStorage.setItem('user_email', data.email);
        
        if (data.role === 'admin') {
          navigate('/app/demo-requests');
        } else {
          navigate('/app');
        }
      } else {
        setIsLogin(true);
        setError('Registration successful. Please log in.');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-gray-900 via-background to-background px-4">
      <div className="w-full max-w-md">
        <div className="flex flex-col items-center mb-8">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary to-accent flex items-center justify-center font-bold text-white shadow-lg shadow-primary/20 mb-4">
            <Activity size={24} />
          </div>
          <h1 className="text-3xl font-bold text-white tracking-tight">RetainIQ</h1>
          <p className="text-gray-400 mt-2">Sign in to your account</p>
        </div>

        <div className="glass-panel p-8">
          {error && (
            <div className={`p-3 rounded-lg text-sm mb-6 ${error.includes('successful') ? 'bg-success/10 text-success border border-success/20' : 'bg-danger/10 text-danger border border-danger/20'}`}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-400 mb-2">Email Address</label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" size={18} />
                <input 
                  type="email" 
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-gray-950 border border-gray-700 rounded-lg pl-10 pr-4 py-3 text-sm focus:outline-none focus:border-primary transition-colors text-white"
                  placeholder="admin@retainiq.com"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-400 mb-2">Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" size={18} />
                <input 
                  type="password" 
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full bg-gray-950 border border-gray-700 rounded-lg pl-10 pr-4 py-3 text-sm focus:outline-none focus:border-primary transition-colors text-white"
                  placeholder="••••••••"
                />
              </div>
            </div>

            {!isLogin && (
               <div>
                  <label className="block text-sm font-medium text-gray-400 mb-2">Account Type</label>
                  <select 
                    value={role}
                    onChange={(e) => setRole(e.target.value)}
                    className="w-full bg-gray-950 border border-gray-700 rounded-lg px-4 py-3 text-sm focus:outline-none focus:border-primary transition-colors text-white"
                  >
                     <option value="customer">I am a Customer</option>
                     <option value="admin">I am an Administrator</option>
                  </select>
               </div>
            )}

            <button 
              type="submit" 
              disabled={loading}
              className="w-full py-3 px-4 rounded-lg bg-gradient-to-r from-primary to-accent text-white font-medium hover:opacity-90 transition-opacity flex items-center justify-center gap-2 mt-4"
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                isLogin ? <><LogIn size={18} /> Sign In</> : <><UserPlus size={18} /> Create Account</>
              )}
            </button>
          </form>

          <div className="mt-6 text-center text-sm text-gray-400">
            {isLogin ? "Don't have an account? " : "Already have an account? "}
            <button 
              onClick={() => { setIsLogin(!isLogin); setError(''); }} 
              className="text-primary hover:text-primary/80 font-medium transition-colors"
            >
              {isLogin ? "Register here" : "Sign In"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
""")

write("frontend/src/pages/UploadData.tsx", """
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { UploadCloud, CheckCircle, FileUp } from 'lucide-react';

export default function UploadData() {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [status, setStatus] = useState<'idle' | 'success'>('idle');

  const handlePredict = async () => {
    setIsUploading(true);
    setTimeout(() => {
      setIsUploading(false);
      setStatus('success');
      setTimeout(() => navigate('/app/customers'), 1200);
    }, 2000);
  };

  return (
    <div className="max-w-3xl mx-auto py-12 text-white">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Upload Customer Data</h1>
        <p className="text-gray-400">Upload your CSV file to generate churn predictions using the trained Random Forest model.</p>
      </div>

      <div className="glass-panel p-12 text-center border-dashed border-2 border-gray-700 hover:border-primary/50 transition-colors">
        <div className="w-16 h-16 bg-gray-800 rounded-full flex items-center justify-center mx-auto mb-6">
          <UploadCloud className="text-primary" size={32} />
        </div>
        <h3 className="text-xl font-semibold mb-2">Drag & Drop your CSV</h3>
        <p className="text-gray-500 mb-8 max-w-sm mx-auto">Make sure your file contains customer demographic and billing indicators.</p>
        
        <label className="px-6 py-3 bg-panel border hover:bg-gray-800 border-gray-600 rounded-lg cursor-pointer transition-colors font-medium">
          Select File
          <input type="file" className="hidden" accept=".csv" onChange={e => setFile(e.target.files?.[0] || null)} />
        </label>
        
        {file && (
          <div className="mt-8 p-4 bg-gray-900/50 rounded-lg flex items-center justify-between text-left">
            <div className="flex items-center gap-3 w-full">
              <FileUp className="text-accent" />
              <div className="flex-1">
                <p className="text-sm font-medium">{file.name}</p>
                <p className="text-xs text-gray-500">{(file.size / 1024).toFixed(2)} KB - Ready for validation</p>
              </div>
              <button 
                onClick={handlePredict}
                disabled={isUploading || status === 'success'}
                className="px-4 py-2 bg-primary text-white rounded-md text-sm font-medium hover:bg-primary/90 disabled:opacity-50"
              >
                {isUploading ? 'Predicting...' : status === 'success' ? 'Complete!' : 'Run Prediction'}
              </button>
            </div>
          </div>
        )}
        
        {status === 'success' && (
           <div className="mt-4 flex items-center justify-center gap-2 text-success text-sm font-medium bg-success/10 p-3 rounded-lg animate-pulse">
             <CheckCircle size={18} /> Prediction complete! Redirecting to results...
           </div>
        )}
      </div>
    </div>
  );
}
""")
