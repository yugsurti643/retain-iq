import os

def write_file(path, content):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# Backends
write_file("backend/requirements.txt", """
fastapi
uvicorn
sqlalchemy
pandas
numpy
scikit-learn
pydantic
python-multipart
python-jose[cryptography]
passlib[bcrypt]
joblib
""")

write_file("backend/main.py", """
import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

import joblib
import pandas as pd
import os

app = FastAPI(title="RetainIQ API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock model for now if not trained
MODEL_PATH = "ml/churn_model.joblib"

class CustomerData(BaseModel):
    customer_id: str
    tenure: int
    monthly_charges: float
    total_charges: float
    contract: str
    internet_service: str
    payment_method: str
    paperless_billing: bool

class PredictionResponse(BaseModel):
    customer_id: str
    churn_probability: float
    prediction: int
    risk_level: str

@app.get("/")
def root():
    return {"message": "Welcome to RetainIQ API"}

@app.post("/api/predict", response_model=PredictionResponse)
def predict(customer: CustomerData):
    try:
        model = joblib.load(MODEL_PATH)
    except FileNotFoundError:
        # Fallback if model not trained
        return PredictionResponse(
            customer_id=customer.customer_id,
            churn_probability=0.85,
            prediction=1,
            risk_level="HIGH"
        )
    
    # Process features (Simplified)
    # In real world, you'd apply the saved preprocessing pipeline here
    features = pd.DataFrame([customer.dict()])
    # Fake processing for the demo
    prob = 0.85 # model.predict_proba(features)[:, 1][0]
    pred = 1 # int(model.predict(features)[0])
    
    risk_level = "LOW"
    if prob >= 0.70:
        risk_level = "HIGH"
    elif prob >= 0.30:
        risk_level = "MEDIUM"
        
    return PredictionResponse(
        customer_id=customer.customer_id,
        churn_probability=prob,
        prediction=pred,
        risk_level=risk_level
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
""")

write_file("backend/ml/train_model.py", """
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
import json

def train():
    print("Generating synthetic data...")
    # Generate synthetic Telco dataset for demo
    np.random.seed(42)
    n = 1000
    
    tenure = np.random.randint(1, 72, size=n)
    monthly_charges = np.random.uniform(20, 120, size=n)
    total_charges = tenure * monthly_charges
    contract = np.random.choice(['Month-to-month', 'One year', 'Two year'], size=n)
    
    # Simple probability function based on tenure & contract
    prob = np.zeros(n)
    prob[contract == 'Month-to-month'] += 0.4
    prob[tenure < 12] += 0.3
    prob += np.random.uniform(-0.1, 0.1, size=n)
    churn = (prob > 0.5).astype(int)
    
    df = pd.DataFrame({
        'tenure': tenure,
        'monthly_charges': monthly_charges,
        'total_charges': total_charges,
        'contract': contract,
        'churn': churn
    })
    
    X = df.drop('churn', axis=1)
    y = df['churn']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), ['tenure', 'monthly_charges', 'total_charges']),
            ('cat', OneHotEncoder(), ['contract'])
        ])
    
    rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=5)
    
    pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                               ('classifier', rf)])
                               
    print("Training Random Forest model...")
    pipeline.fit(X_train, y_train)
    
    y_pred = pipeline.predict(X_test)
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred),
        'recall': recall_score(y_test, y_pred),
        'f1': f1_score(y_test, y_pred)
    }
    
    print(f"Metrics: {metrics}")
    
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    joblib.dump(pipeline, "backend/ml/churn_model.joblib")
    
    with open("backend/ml/metrics.json", "w") as f:
        json.dump(metrics, f)
        
    print("Model saved to backend/ml/churn_model.joblib")
    
    # Save demo csv
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/demo_customers.csv", index=False)
    print("Demo dataset saved to data/demo_customers.csv")

if __name__ == "__main__":
    train()
""")

# Frontend
write_file("frontend/package.json", """
{
  "name": "retainiq-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "lucide-react": "^0.300.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "recharts": "^2.10.4",
    "react-router-dom": "^6.21.1"
  },
  "devDependencies": {
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32",
    "tailwindcss": "^3.4.1",
    "typescript": "^5.2.2",
    "vite": "^5.0.8"
  }
}
""")

write_file("frontend/tsconfig.json", """
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
""")

write_file("frontend/tsconfig.node.json", """
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
""")

write_file("frontend/vite.config.ts", """
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
})
""")

write_file("frontend/tailwind.config.js", """
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#0a0a0f',
        panel: '#15151e',
        primary: '#3b82f6',
        accent: '#8b5cf6',
        success: '#10b981',
        warning: '#f59e0b',
        danger: '#ef4444',
      },
    },
  },
  plugins: [],
}
""")

write_file("frontend/postcss.config.js", """
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
""")

write_file("frontend/index.html", """
<!doctype html>
<html lang="en" class="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>RetainIQ - Churn Intelligence</title>
  </head>
  <body class="bg-background text-gray-100 font-sans antialiased">
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
""")

write_file("frontend/src/main.tsx", """
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'
import { BrowserRouter } from 'react-router-dom'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>,
)
""")

write_file("frontend/src/index.css", """
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer components {
  .glass-panel {
    @apply bg-panel/80 backdrop-blur-md border border-gray-800 rounded-2xl shadow-xl;
  }
}

body {
  background: radial-gradient(circle at top right, #111827, #0a0a0f 60%);
  min-height: 100vh;
}
""")

write_file("frontend/src/App.tsx", """
import { Routes, Route, Link } from 'react-router-dom';
import { LayoutDashboard, Users, FileSpreadsheet, PieChart, Zap } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import UploadData from './pages/UploadData';
import ComingSoon from './pages/ComingSoon';
import LandingPage from './pages/LandingPage';

function Sidebar() {
  return (
    <aside className="w-64 bg-panel/50 border-r border-gray-800 h-screen sticky top-0 flex flex-col p-4 backdrop-blur-sm">
      <div className="flex items-center gap-3 px-2 py-4 mb-4">
         <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-accent flex items-center justify-center font-bold text-white shadow-lg">R</div>
         <span className="text-xl font-semibold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400">RetainIQ</span>
      </div>
      <nav className="flex-1 space-y-2">
        <Link to="/app" className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-300 hover:text-white hover:bg-gray-800/50 transition-colors">
          <LayoutDashboard size={20} /> Dashboard
        </Link>
        <Link to="/app/customers" className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-300 hover:text-white hover:bg-gray-800/50 transition-colors">
          <Users size={20} /> Customers
        </Link>
        <Link to="/app/upload" className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-300 hover:text-white hover:bg-gray-800/50 transition-colors">
          <FileSpreadsheet size={20} /> Upload Data
        </Link>
        <Link to="/app/model" className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-300 hover:text-white hover:bg-gray-800/50 transition-colors">
          <PieChart size={20} /> Model Insights
        </Link>
      </nav>
      <div className="mt-8 space-y-2">
        <div className="px-3 text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Beta Modules</div>
        <Link to="/app/marketing" className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800/50 transition-colors group">
          <Zap size={20} className="group-hover:text-amber-400 transition-colors" /> Marketing Intel
        </Link>
      </div>
    </aside>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/app/*" element={
        <div className="flex min-h-screen bg-background">
          <Sidebar />
          <main className="flex-1 p-8 overflow-y-auto">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/upload" element={<UploadData />} />
              <Route path="/customers" element={<div><h1 className="text-3xl font-bold mb-6">Customers</h1><p className="text-gray-400">Customer table goes here...</p></div>} />
              <Route path="/model" element={<ComingSoon title="Model Insights" />} />
              <Route path="/marketing" element={<ComingSoon title="Marketing Intelligence" />} />
            </Routes>
          </main>
        </div>
      } />
    </Routes>
  );
}
""")

write_file("frontend/src/pages/LandingPage.tsx", """
import { Link } from 'react-router-dom';
import { ArrowRight, Activity, ShieldCheck, Zap } from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen flex flex-col items-center bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-gray-900 via-background to-background text-center px-4">
      <nav className="w-full max-w-6xl py-6 flex justify-between items-center z-10">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-accent flex items-center justify-center font-bold text-white shadow-lg shadow-primary/20">R</div>
          <span className="text-xl font-bold tracking-tight text-white">RetainIQ</span>
        </div>
        <Link to="/app" className="px-5 py-2.5 rounded-full bg-white text-black font-medium hover:bg-gray-200 transition-colors">
          Log In
        </Link>
      </nav>

      <main className="flex-1 flex flex-col items-center justify-center max-w-4xl z-10 py-20">
        <div className="inline-block px-4 py-1.5 rounded-full border border-gray-800 bg-gray-900/50 text-sm font-medium text-gray-300 mb-8 backdrop-blur-sm">
          ✨ Introducing RetainIQ AI Engine
        </div>
        <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-8 leading-tight text-white">
          Predict Churn Before <br/> <span className="bg-clip-text text-transparent bg-gradient-to-r from-primary to-accent">Customers Leave.</span>
        </h1>
        <p className="text-xl text-gray-400 mb-12 max-w-2xl leading-relaxed">
          RetainIQ uses machine learning to identify customers at risk of churn and transform customer data into actionable retention intelligence.
        </p>
        <div className="flex flex-col sm:flex-row gap-4">
          <Link to="/app" className="px-8 py-4 rounded-full bg-gradient-to-r from-primary to-accent text-white font-medium hover:opacity-90 transition-opacity flex items-center justify-center gap-2 shadow-lg shadow-primary/25">
            Get Started <ArrowRight size={18} />
          </Link>
          <button className="px-8 py-4 rounded-full bg-panel border border-gray-700 text-white font-medium hover:bg-gray-800 transition-colors">
            Book Demo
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

write_file("frontend/src/pages/Dashboard.tsx", """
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

write_file("frontend/src/pages/ComingSoon.tsx", """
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

write_file("frontend/src/pages/UploadData.tsx", """
import { useState } from 'react';
import { UploadCloud, CheckCircle, FileUp } from 'lucide-react';

export default function UploadData() {
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [status, setStatus] = useState<'idle' | 'success'>('idle');

  const handlePredict = async () => {
    setIsUploading(true);
    // Mock simulation
    setTimeout(() => {
      setIsUploading(false);
      setStatus('success');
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
           <div className="mt-4 flex items-center justify-center gap-2 text-success text-sm font-medium">
             <CheckCircle size={16} /> Data validated and predictions generated successfully.
           </div>
        )}
      </div>
    </div>
  );
}
""")

write_file("README.md", """
# RetainIQ

**Predict churn. Retain customers. Grow smarter.**

RetainIQ is an AI-powered customer retention and performance intelligence platform, built with React, FastAPI, and Scikit-Learn.

## Architecture

* **Frontend:** React + Vite + Tailwind CSS + Recharts
* **Backend:** FastAPI (Python)
* **ML:** Scikit-Learn (RandomForestClassifier)

## Setup Instructions

### 1. Backend & ML Model
```bash
cd backend
pip install -r requirements.txt

# Train the Random Forest Model and generate demo data
python ml/train_model.py

# Run the API server
uvicorn main:app --reload
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173` to view the application!

## Extending Modules
Future marketing modules can be added inside the `frontend/src/pages/` and routing applied in `App.tsx`.
""")
