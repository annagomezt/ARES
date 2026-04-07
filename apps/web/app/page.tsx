import Link from "next/link";
import {
  ArrowRight,
  CircleDot,
  FileText,
  Flag,
  Gauge,
  GitCompare,
  Radar,
  ShieldCheck,
  TimerReset,
} from "lucide-react";

const quickStats = [
  { label: "Core", value: "ARES V6" },
  { label: "Modules", value: "4 active" },
  { label: "Replay", value: "Battle + Race" },
  { label: "Output", value: "Strategy reports" },
];

const modules = [
  {
    eyebrow: "Dashboard",
    title: "Strategy reading",
    description:
      "Visualize recommendation, pit window, pace distribution, tyre guidance and risk in a cleaner race-engineering view.",
    href: "/dashboard",
    cta: "Open Dashboard",
    icon: Gauge,
    status: "Primary",
  },
  {
    eyebrow: "Compare",
    title: "Driver vs driver",
    description:
      "Compare two exported runs from the same round with deltas, winner logic, tyre plan context and battle-oriented reading.",
    href: "/compare",
    cta: "Open Compare",
    icon: GitCompare,
    status: "Live",
  },
  {
    eyebrow: "Race",
    title: "Race control replay",
    description:
      "Track multiple drivers, tyre wear, pit stops, neutralizations and live race flow in a visual control-room environment.",
    href: "/race",
    cta: "Open Race",
    icon: Radar,
    status: "New",
  },
  {
    eyebrow: "Reports",
    title: "Exported evidence",
    description:
      "Consume final reports, charts and generated artifacts from the stable ARES pipeline with a polished product layer.",
    href: "/docs",
    cta: "Open Docs",
    icon: FileText,
    status: "Stable",
  },
];

const capabilities = [
  "Monte Carlo ready",
  "Pit optimizer",
  "Tyre advisor",
  "Battle replay",
  "Race control",
  "Exported evidence",
];

export default function HomePage() {
  return (
    <main className="px-6 pb-20 pt-12 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2.25rem] border border-white/10 bg-white/[0.03] p-8 lg:p-10">
          <div className="grid gap-8 xl:grid-cols-[minmax(0,1.15fr)_380px]">
            <div className="flex flex-col justify-between">
              <div>
                <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                  ARES V6
                </p>

                <h1 className="mt-5 max-w-4xl text-5xl font-semibold tracking-tight sm:text-7xl">
                  Autonomous Racing
                  <span className="block text-zinc-500">
                    Engineering System
                  </span>
                </h1>

                <p className="mt-6 max-w-2xl text-lg leading-8 text-zinc-300">
                  Premium interface for race strategy, simulation outputs, driver
                  comparison, live replay and visual decision support built on top
                  of the ARES core.
                </p>

                <div className="mt-8 flex flex-wrap gap-4">
                  <Link
                    href="/dashboard"
                    className="inline-flex items-center gap-2 rounded-full bg-orange-500 px-6 py-3 text-sm font-medium text-black transition hover:bg-orange-400"
                  >
                    Open Dashboard
                    <ArrowRight size={16} />
                  </Link>

                  <Link
                    href="/compare"
                    className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                  >
                    Open Compare
                  </Link>

                  <Link
                    href="/race"
                    className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                  >
                    Open Race
                  </Link>

                  <Link
                    href="/docs"
                    className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                  >
                    Open Docs
                  </Link>
                </div>
              </div>

              <div className="mt-10 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {quickStats.map((item) => (
                  <div
                    key={item.label}
                    className="rounded-2xl border border-white/10 bg-black/20 p-4"
                  >
                    <p className="text-[11px] uppercase tracking-[0.24em] text-zinc-500">
                      {item.label}
                    </p>
                    <p className="mt-3 text-sm font-medium text-white">
                      {item.value}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-[2rem] border border-white/10 bg-black/20 p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                    System preview
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold">
                    Race engineering layer
                  </h2>
                </div>

                <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                  Active
                </div>
              </div>

              <div className="mt-6 grid gap-3 sm:grid-cols-2">
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <Flag size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Strategy
                    </p>
                  </div>
                  <p className="mt-3 text-xl font-semibold text-white">
                    S1 one stop optimized
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Nominal scenario
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <TimerReset size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Best pit
                    </p>
                  </div>
                  <p className="mt-3 text-xl font-semibold text-white">
                    Lap 21
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Window 12–46
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <CircleDot size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Race status
                    </p>
                  </div>
                  <p className="mt-3 text-xl font-semibold text-white">
                    GREEN
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Multi-car replay ready
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <ShieldCheck size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Evidence
                    </p>
                  </div>
                  <p className="mt-3 text-xl font-semibold text-white">
                    Reports loaded
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Charts and outputs available
                  </p>
                </div>
              </div>

              <div className="mt-6">
                <p className="text-sm font-medium text-zinc-200">Live stack</p>
                <div className="mt-4 flex flex-wrap gap-2">
                  {capabilities.map((item) => (
                    <span
                      key={item}
                      className="rounded-full border border-white/10 bg-white/[0.03] px-3 py-2 text-xs text-zinc-300"
                    >
                      {item}
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-6 grid gap-3 sm:grid-cols-2">
                <Link
                  href="/dashboard"
                  className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-4 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.06]"
                >
                  Open Dashboard
                </Link>
                <Link
                  href="/compare"
                  className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-4 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.06]"
                >
                  Open Compare
                </Link>
                <Link
                  href="/race"
                  className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-4 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.06]"
                >
                  Open Race
                </Link>
                <Link
                  href="/docs"
                  className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-4 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.06]"
                >
                  Open Docs
                </Link>
              </div>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 xl:grid-cols-4">
          {modules.map((module) => {
            const Icon = module.icon;

            return (
              <div
                key={module.title}
                className="rounded-[1.75rem] border border-white/10 bg-white/[0.03] p-6"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                      {module.eyebrow}
                    </p>
                    <h2 className="mt-3 text-2xl font-semibold">
                      {module.title}
                    </h2>
                  </div>

                  <div className="rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                    <Icon size={18} />
                  </div>
                </div>

                <p className="mt-4 text-sm leading-7 text-zinc-400">
                  {module.description}
                </p>

                <div className="mt-6 flex items-center justify-between gap-4">
                  <span className="rounded-full border border-white/10 bg-black/20 px-3 py-2 text-xs text-zinc-300">
                    {module.status}
                  </span>

                  <Link
                    href={module.href}
                    className="text-sm font-medium text-white transition hover:text-orange-300"
                  >
                    {module.cta}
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
                Product view
              </p>
              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                Built for strategy,
                <span className="block text-zinc-500">
                  comparison and race visualization.
                </span>
              </h2>
              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                ARES V6 combines exported simulation intelligence with a premium
                front-end layer for strategy reading, battle analysis, race
                replay and technical evidence consumption.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                Included modules
              </p>

              <div className="mt-4 space-y-3">
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300">
                  Dashboard interface
                </div>
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300">
                  Head-to-head compare
                </div>
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300">
                  Race control replay
                </div>
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300">
                  Technical documents
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}