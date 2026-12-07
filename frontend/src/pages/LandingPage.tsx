import { ArrowRight, TrendingUp, ShieldCheck, Sparkles, BrainCircuit, Gauge, Users, CheckCircle2 } from 'lucide-react';
import { Link } from 'react-router-dom';

const statCards = [
  { label: 'Risk score confidence', value: '96%', detail: '+18% uplift' },
  { label: 'Attrition reduction', value: '31%', detail: 'in 90 days' },
  { label: 'Time saved', value: '12 hrs', detail: 'per week' },
];

const signalPills = ['Churn prediction', 'Smart segmentation', 'AI action plans'];

const features = [
  { icon: Gauge, title: 'Early churn detection', text: 'Spot the accounts most likely to churn before they disengage by combining behavioral, billing, and contract signals into one live risk view.' },
  { icon: BrainCircuit, title: 'AI-guided action plans', text: 'Turn prediction into action with recommended next steps, owner routing, and customer-specific retention playbooks.' },
  { icon: Users, title: 'Smarter segmentation', text: 'Organize at-risk customers into the right playbooks so the team prioritizes where attention will have the highest impact.' },
];

const steps = [
  { number: '01', title: 'Connect customer data', text: 'Upload any key customer and revenue signals to build a single operational view of retention risk.' },
  { number: '02', title: 'Score and prioritize', text: 'Model churn risk automatically and surface the customers your team should reach out to first.' },
  { number: '03', title: 'Act and retain', text: 'Use AI-driven insight to improve outreach and close the loop with measurable retention gains.' },
];

export default function LandingPage() {
  return (
    <main className="relative isolate overflow-x-hidden px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl">
        <header className="sticky top-4 z-40 mx-auto flex max-w-6xl items-center justify-between rounded-full border border-white/10 bg-slate-950/80 px-4 py-3 shadow-[0_12px_25px_rgba(2,6,23,0.18)]">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-300 to-cyan-500 font-bold text-slate-950 shadow-lg shadow-cyan-500/20">R</div>
            <div className="display-title text-lg font-semibold text-white">Retain<span className="text-cyan-300">IQ</span></div>
          </div>

          <nav className="hidden items-center gap-2 text-sm text-slate-300 md:flex">
            <a href="#insights" className="nav-link rounded-full px-3 py-1.5 transition hover:text-white">Overview</a>
            <Link to="/pricing" className="nav-link rounded-full px-3 py-1.5 transition hover:text-white">Pricing</Link>
          </nav>

          <div className="flex items-center gap-2">
            <Link to="/login" className="rounded-full border border-white/10 bg-white/[0.02] px-3 py-2 text-sm font-medium text-slate-200 transition hover:border-cyan-400/40 hover:text-white">Sign in</Link>
            <Link to="/request-demo" className="rounded-full bg-cyan-300 px-3.5 py-2 text-sm font-semibold text-slate-950 shadow-[0_0_25px_rgba(103,232,249,0.35)] transition hover:bg-cyan-200">Request a demo</Link>
          </div>
        </header>

        <section id="overview" className="hero-shell scroll-mt-28 mt-10 w-full px-5 py-8 sm:px-8 sm:py-10 lg:px-10 lg:py-12">
          <div className="mx-auto max-w-4xl text-center">
            <div className="inline-flex items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/5 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.28em] text-cyan-200 sm:text-[11px]">
              <Sparkles size={12} className="text-cyan-300" />
              RetainIQ / Customer intelligence
            </div>

            <h1 className="display-title mt-7 text-5xl font-medium leading-[0.9] tracking-[-0.06em] text-white sm:text-7xl lg:text-[7.2rem]">
              Know who is leaving<br />
              before they do.
            </h1>

            <p className="mx-auto mt-6 max-w-2xl text-base leading-8 text-slate-300 sm:text-xl">
              Predict churn early, focus your team on the customers who need attention, and turn retention into a repeatable advantage.
            </p>

            <div className="mt-8 flex flex-wrap justify-center gap-3">
              <Link
                to="/request-demo"
                className="group inline-flex items-center justify-center gap-2 rounded-2xl bg-cyan-300 px-6 py-3.5 text-base font-semibold text-slate-950 shadow-[0_0_35px_rgba(103,232,249,0.35)] transition hover:-translate-y-0.5 hover:bg-cyan-200"
              >
                Request a demo
                <ArrowRight size={18} className="transition group-hover:translate-x-0.5" />
              </Link>
            </div>

            <div className="mt-8 flex flex-wrap items-center justify-center gap-2 text-xs font-medium uppercase tracking-[0.22em] text-slate-400">
              {signalPills.map((pill) => (
                <span key={pill} className="rounded-full border border-white/10 bg-white/[0.02] px-2.5 py-1.5">
                  {pill}
                </span>
              ))}
            </div>
          </div>

          <div className="scroll-mt-28 mt-10 grid gap-4 md:grid-cols-3">
            {statCards.map((card) => (
              <div key={card.label} className="stat-card rounded-2xl border border-white/10 bg-white/[0.02] p-4 text-left">
                <div className="mb-2 flex items-center justify-between">
                  <span className="text-[11px] uppercase tracking-[0.2em] text-slate-400">{card.label}</span>
                  <TrendingUp size={16} className="text-cyan-300" />
                </div>
                <div className="text-3xl font-semibold text-white">{card.value}</div>
                <div className="mt-1 text-sm text-slate-400">{card.detail}</div>
              </div>
            ))}
          </div>

          <div id="pricing" className="mt-8 flex items-center justify-center gap-3 text-center text-xs uppercase tracking-[0.28em] text-slate-500">
            <ShieldCheck size={14} className="text-cyan-300" />
            Predict churn. Retain customers. Grow smarter.
          </div>
        </section>

        <section id="insights" className="mt-10 grid gap-5 md:grid-cols-3">
          {features.map(({ icon: Icon, title, text }) => (
            <article key={title} className="feature-card rounded-3xl border border-white/10 bg-slate-950/40 p-6 shadow-[0_20px_40px_rgba(2,6,23,0.25)]">
              <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-cyan-400/10 text-cyan-300">
                <Icon size={22} />
              </div>
              <h3 className="display-title text-2xl text-white">{title}</h3>
              <p className="mt-3 text-base leading-7 text-slate-300">{text}</p>
            </article>
          ))}
        </section>

        <section className="mt-10 rounded-[2rem] border border-white/10 bg-white/[0.02] p-6 sm:p-8 lg:p-10">
          <div className="mb-8 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="text-[10px] uppercase tracking-[0.24em] text-cyan-300">How it works</p>
              <h2 className="display-title mt-3 text-3xl text-white sm:text-4xl">A clearer path to retention</h2>
            </div>
            <div className="max-w-md text-sm leading-6 text-slate-300">
              Turn rich customer data into smarter outreach without bloating your team with manual churn checks.
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            {steps.map(({ number, title, text }) => (
              <div key={number} className="process-card rounded-2xl border border-white/10 bg-slate-950/40 p-5">
                <div className="text-sm font-semibold uppercase tracking-[0.2em] text-cyan-300">{number}</div>
                <h3 className="mt-4 text-xl font-semibold text-white">{title}</h3>
                <p className="mt-3 text-sm leading-6 text-slate-300">{text}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="mt-10 rounded-[2rem] border border-cyan-400/15 bg-gradient-to-br from-cyan-400/8 to-transparent p-6 sm:p-8 lg:p-10">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-[10px] uppercase tracking-[0.24em] text-cyan-300">Built for revenue teams</p>
              <h2 className="display-title mt-3 text-3xl text-white sm:text-4xl">Prioritize risk, act faster, and protect growth.</h2>
            </div>

            <div className="flex flex-wrap gap-3">
              <Link to="/request-demo" className="rounded-2xl bg-cyan-300 px-5 py-3 font-semibold text-slate-950 transition hover:bg-cyan-200">Book a demo</Link>
              <Link to="/pricing" className="rounded-2xl border border-white/10 bg-white/[0.02] px-5 py-3 font-semibold text-white transition hover:border-cyan-400/40 hover:text-cyan-200">Pricing</Link>
            </div>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-3">
            {['AI-powered scoring', 'Faster intervention cycles', 'Clear team accountability'].map((item) => (
              <div key={item} className="flex items-center gap-2 rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3 text-sm text-slate-200">
                <CheckCircle2 size={16} className="text-cyan-300" />
                {item}
              </div>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
