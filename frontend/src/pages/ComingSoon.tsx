type ComingSoonProps = {
  title: string;
};

export default function ComingSoon({ title }: ComingSoonProps) {
  return (
    <main className="flex min-h-screen items-center justify-center px-6 py-12">
      <section className="w-full max-w-4xl rounded-[2rem] border border-white/10 bg-[linear-gradient(135deg,rgba(8,14,20,0.98),rgba(11,19,27,0.9))] p-8 text-center shadow-[0_30px_80px_rgba(2,6,23,0.75)] sm:p-12">
        <p className="text-[10px] uppercase tracking-[0.28em] text-cyan-300">RetainIQ</p>
        <h1 className="display-title mt-4 text-4xl font-bold text-white sm:text-6xl">{title}</h1>
        <p className="mx-auto mt-5 max-w-2xl text-base leading-7 text-slate-300 sm:text-lg">
          We are preparing the next pricing experience for customers, teams, and revenue organizations.
        </p>
        <div className="mt-8 inline-flex rounded-full border border-cyan-400/20 bg-cyan-400/5 px-4 py-2 text-sm font-medium uppercase tracking-[0.22em] text-cyan-200">
          Coming soon
        </div>
      </section>
    </main>
  );
}
