import Link from "next/link";
import {
  ArrowRight,
  Boxes,
  FileText,
  FlaskConical,
  FolderOpen,
  GitBranch,
  LayoutDashboard,
  Radar,
  ShieldCheck,
} from "lucide-react";

const docSections = [
  {
    eyebrow: "Overview",
    title: "Project foundation",
    description:
      "High-level technical notes about ARES V6, its purpose, product layer and relationship with the stable simulation core.",
    href: "/docs/overview",
    cta: "Open overview",
    icon: FileText,
    status: "Core",
  },
  {
    eyebrow: "Architecture",
    title: "System architecture",
    description:
      "Understand how data flows from exported runs into the dashboard, compare, battle and race control interfaces.",
    href: "/docs/architecture",
    cta: "Open architecture",
    icon: Boxes,
    status: "System",
  },
  {
    eyebrow: "Simulation",
    title: "Pipeline and strategy logic",
    description:
      "Reference the Monte Carlo layer, pit optimizer, tyre advisor, risk interpretation and final report generation.",
    href: "/docs/pipeline",
    cta: "Open pipeline",
    icon: FlaskConical,
    status: "Engine",
  },
  {
    eyebrow: "Frontend",
    title: "Interface modules",
    description:
      "Documentation for dashboard, compare, race replay and the visual patterns used across the premium interface.",
    href: "/docs/frontend",
    cta: "Open frontend",
    icon: LayoutDashboard,
    status: "UI",
  },
];

const quickLinks = [
  { label: "Dashboard module", href: "/dashboard" },
  { label: "Compare module", href: "/compare" },
  { label: "Race module", href: "/race" },
  { label: "Home", href: "/" },
];

const evidenceItems = [
  "Final reports",
  "Monte Carlo charts",
  "Pit optimizer figures",
  "Tyre plan guidance",
  "Battle replay layer",
  "Race control visualization",
];

export default function DocsPage() {
  return (
    <main className="px-6 pb-20 pt-12 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2.25rem] border border-white/10 bg-white/[0.03] p-8 lg:p-10">
          <div className="grid gap-8 xl:grid-cols-[minmax(0,1.15fr)_380px]">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Technical docs
              </p>

              <h1 className="mt-5 text-5xl font-semibold tracking-tight sm:text-7xl">
                Documentation
                <span className="block text-zinc-500">
                  architecture and support
                </span>
              </h1>

              <p className="mt-6 max-w-2xl text-lg leading-8 text-zinc-300">
                Technical notes, architecture reading, simulation pipeline
                support and project documentation for the ARES V6 interface and
                its engineering workflow.
              </p>

              <div className="mt-8 flex flex-wrap gap-4">
                <Link
                  href="/docs/overview"
                  className="inline-flex items-center gap-2 rounded-full bg-orange-500 px-6 py-3 text-sm font-medium text-black transition hover:bg-orange-400"
                >
                  Open overview
                  <ArrowRight size={16} />
                </Link>

                <Link
                  href="/docs/architecture"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Architecture
                </Link>

                <Link
                  href="/docs/pipeline"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Pipeline
                </Link>
              </div>

              <div className="mt-10 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <p className="text-[11px] uppercase tracking-[0.24em] text-zinc-500">
                    Focus
                  </p>
                  <p className="mt-3 text-sm font-medium text-white">
                    Technical reference
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <p className="text-[11px] uppercase tracking-[0.24em] text-zinc-500">
                    Layer
                  </p>
                  <p className="mt-3 text-sm font-medium text-white">
                    Product + simulation
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <p className="text-[11px] uppercase tracking-[0.24em] text-zinc-500">
                    Scope
                  </p>
                  <p className="mt-3 text-sm font-medium text-white">
                    UI, logic and reports
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <p className="text-[11px] uppercase tracking-[0.24em] text-zinc-500">
                    Usage
                  </p>
                  <p className="mt-3 text-sm font-medium text-white">
                    TCC support
                  </p>
                </div>
              </div>
            </div>

            <div className="rounded-[2rem] border border-white/10 bg-black/20 p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                    Docs preview
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold">
                    Technical map
                  </h2>
                </div>

                <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                  Available
                </div>
              </div>

              <div className="mt-6 space-y-3">
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <GitBranch size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Architecture
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Data flow and modules
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Core → exported runs → product interface
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <FolderOpen size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Outputs
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Reports and figures
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Generated charts, strategy evidence and report reading
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <Radar size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Replay
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Battle and race layer
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Driver tracking, pit logic, tyre wear and race events
                  </p>
                </div>
              </div>

              <div className="mt-6 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                <p className="text-sm font-medium text-zinc-200">
                  Available evidence
                </p>

                <div className="mt-4 flex flex-wrap gap-2">
                  {evidenceItems.map((item) => (
                    <span
                      key={item}
                      className="rounded-full border border-white/10 bg-black/20 px-3 py-2 text-xs text-zinc-300"
                    >
                      {item}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 xl:grid-cols-4">
          {docSections.map((section) => {
            const Icon = section.icon;

            return (
              <div
                key={section.title}
                className="rounded-[1.75rem] border border-white/10 bg-white/[0.03] p-6"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                      {section.eyebrow}
                    </p>
                    <h2 className="mt-3 text-2xl font-semibold">
                      {section.title}
                    </h2>
                  </div>

                  <div className="rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                    <Icon size={18} />
                  </div>
                </div>

                <p className="mt-4 text-sm leading-7 text-zinc-400">
                  {section.description}
                </p>

                <div className="mt-6 flex items-center justify-between gap-4">
                  <span className="rounded-full border border-white/10 bg-black/20 px-3 py-2 text-xs text-zinc-300">
                    {section.status}
                  </span>

                  <Link
                    href={section.href}
                    className="text-sm font-medium text-white transition hover:text-orange-300"
                  >
                    {section.cta}
                  </Link>
                </div>
              </div>
            );
          })}
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_300px] lg:items-start">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Documentation scope
              </p>
              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                Built to explain the system,
                <span className="block text-zinc-500">
                  not only to present it.
                </span>
              </h2>
              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                This area centralizes technical interpretation of the project:
                architecture, simulation outputs, evidence handling, interface
                modules and implementation support for academic presentation and
                engineering understanding.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                Quick links
              </p>

              <div className="mt-4 space-y-3">
                {quickLinks.map((item) => (
                  <Link
                    key={item.label}
                    href={item.href}
                    className="block rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300 transition hover:bg-white/[0.06]"
                  >
                    {item.label}
                  </Link>
                ))}
              </div>

              <div className="mt-5 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                <div className="flex items-center gap-3">
                  <ShieldCheck size={16} className="text-orange-300" />
                  <p className="text-sm font-medium text-zinc-200">
                    Support layer
                  </p>
                </div>
                <p className="mt-3 text-sm leading-7 text-zinc-400">
                  Architecture explanation, reading guidance and technical
                  support for the TCC presentation flow.
                </p>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}