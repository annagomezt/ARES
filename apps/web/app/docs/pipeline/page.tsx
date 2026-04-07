import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  BarChart3,
  BrainCircuit,
  CircleDot,
  FileBarChart2,
  Flag,
  GitBranch,
  ShieldAlert,
  TimerReset,
  Waves,
} from "lucide-react";

const pipelineSteps = [
  {
    title: "Run input",
    description:
      "A race case is defined by season, round and driver selection, creating the base context for the exported engineering output.",
    icon: CircleDot,
  },
  {
    title: "Simulation output",
    description:
      "The core generates recommendation data, score ranking, p50/p90 timing evidence and additional strategy-related values.",
    icon: BrainCircuit,
  },
  {
    title: "Pit optimization",
    description:
      "Pit timing evidence is extracted as a best pit lap and interpreted as an optimized intervention window for the nominal scenario.",
    icon: TimerReset,
  },
  {
    title: "Tyre guidance",
    description:
      "The tyre plan layer defines start compound, next stint compound, reference pit timing and advisor notes for race reading.",
    icon: Waves,
  },
];

const evidenceCards = [
  {
    eyebrow: "Strategy",
    title: "Recommended strategy",
    description:
      "The primary recommendation is displayed as the leading strategic outcome derived from the simulation ranking.",
    icon: Flag,
  },
  {
    eyebrow: "Distribution",
    title: "p50 / p90 reading",
    description:
      "Median and tail timing values are used to explain both pace expectation and uncertainty spread.",
    icon: BarChart3,
  },
  {
    eyebrow: "Risk",
    title: "Risk spread",
    description:
      "Risk is interpreted as the delta between p90 and p50, exposing how robust or fragile the scenario appears.",
    icon: ShieldAlert,
  },
  {
    eyebrow: "Reports",
    title: "Exported evidence",
    description:
      "Charts, report structures and generated artifacts provide the stable evidence consumed by the frontend.",
    icon: FileBarChart2,
  },
];

const outputItems = [
  "Recommended strategy",
  "Top strategy ranking",
  "Best pit lap",
  "Pit window context",
  "p50 / p90 timings",
  "Risk spread",
  "Tyre plan guidance",
  "Advisor notes",
];

const logicItems = [
  "The dashboard reads the nominal recommendation for direct interpretation.",
  "The compare module contrasts the same type of evidence across two drivers.",
  "The battle layer transforms race-plan logic into a duel-oriented replay.",
  "The race module extends the reading into multi-car event flow and tyre wear behavior.",
];

export default function DocsPipelinePage() {
  return (
    <main className="px-6 pb-20 pt-12 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2.25rem] border border-white/10 bg-white/[0.03] p-8 lg:p-10">
          <div className="grid gap-8 xl:grid-cols-[minmax(0,1.1fr)_360px]">
            <div>
              <div className="flex flex-wrap items-center gap-3">
                <Link
                  href="/docs"
                  className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-black/20 px-4 py-2 text-sm text-zinc-300 transition hover:bg-white/[0.05]"
                >
                  <ArrowLeft size={16} />
                  Back to docs
                </Link>

                <span className="rounded-full border border-orange-500/20 bg-orange-500/10 px-4 py-2 text-sm text-orange-300">
                  Pipeline
                </span>
              </div>

              <p className="mt-6 text-xs uppercase tracking-[0.35em] text-orange-400">
                Docs / Pipeline
              </p>

              <h1 className="mt-5 text-5xl font-semibold tracking-tight sm:text-7xl">
                Simulation
                <span className="block text-zinc-500">pipeline</span>
              </h1>

              <p className="mt-6 max-w-3xl text-lg leading-8 text-zinc-300">
                This section explains how exported strategy outputs are produced,
                interpreted and transformed into the visual decision-support
                layers used across ARES V6.
              </p>

              <div className="mt-8 flex flex-wrap gap-4">
                <Link
                  href="/docs/frontend"
                  className="inline-flex items-center gap-2 rounded-full bg-orange-500 px-6 py-3 text-sm font-medium text-black transition hover:bg-orange-400"
                >
                  Open frontend docs
                  <ArrowRight size={16} />
                </Link>

                <Link
                  href="/docs/architecture"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Architecture
                </Link>

                <Link
                  href="/dashboard"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Open dashboard
                </Link>
              </div>
            </div>

            <div className="rounded-[2rem] border border-white/10 bg-black/20 p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                    Pipeline snapshot
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold">
                    Evidence flow
                  </h2>
                </div>

                <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                  Active
                </div>
              </div>

              <div className="mt-6 space-y-3">
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <GitBranch size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Inputs
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Season · Round · Driver
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Case definition drives which exported run is interpreted.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <BrainCircuit size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Processing
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Strategy + timing logic
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Recommendation, ranking, pit timing and risk values.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <FileBarChart2 size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Outputs
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Reports and figures
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Stable evidence layer consumed by the interface.
                  </p>
                </div>
              </div>

              <div className="mt-6 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                <p className="text-sm font-medium text-zinc-200">
                  Exported outputs
                </p>

                <div className="mt-4 flex flex-wrap gap-2">
                  {outputItems.map((item) => (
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
          {pipelineSteps.map((item) => {
            const Icon = item.icon;

            return (
              <div
                key={item.title}
                className="rounded-[1.75rem] border border-white/10 bg-white/[0.03] p-6"
              >
                <div className="rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300 w-fit">
                  <Icon size={18} />
                </div>

                <h2 className="mt-4 text-2xl font-semibold">{item.title}</h2>

                <p className="mt-4 text-sm leading-7 text-zinc-400">
                  {item.description}
                </p>
              </div>
            );
          })}
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <div className="grid gap-8 lg:grid-cols-[320px_minmax(0,1fr)] lg:items-start">
            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                Core outputs
              </p>

              <div className="mt-4 space-y-3">
                {outputItems.map((item, index) => (
                  <div
                    key={item}
                    className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300"
                  >
                    {index + 1}. {item}
                  </div>
                ))}
              </div>
            </div>

            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Pipeline interpretation
              </p>

              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                The product layer reads
                <span className="block text-zinc-500">
                  engineering evidence, not assumptions.
                </span>
              </h2>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                The simulation pipeline produces the engineering material that
                supports every visual decision in ARES V6. Rather than inventing
                strategy values in the interface, the frontend is built to read,
                organize and display outputs that were already generated by the
                underlying process.
              </p>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                This is why pages such as dashboard, compare and replay feel
                consistent: they are reading from the same evidence family. The
                presentation may differ by module, but the interpretation always
                starts from the exported strategy output.
              </p>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 xl:grid-cols-4">
          {evidenceCards.map((item) => {
            const Icon = item.icon;

            return (
              <div
                key={item.title}
                className="rounded-[1.75rem] border border-white/10 bg-white/[0.03] p-6"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                      {item.eyebrow}
                    </p>
                    <h2 className="mt-3 text-2xl font-semibold">
                      {item.title}
                    </h2>
                  </div>

                  <div className="rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                    <Icon size={18} />
                  </div>
                </div>

                <p className="mt-4 text-sm leading-7 text-zinc-400">
                  {item.description}
                </p>
              </div>
            );
          })}
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_300px] lg:items-start">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Downstream usage
              </p>
              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                One pipeline,
                <span className="block text-zinc-500">
                  multiple presentation modes.
                </span>
              </h2>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                The same exported evidence can support several product surfaces.
                A recommendation becomes a headline card in the dashboard, a
                comparison row in the compare module, a race plan input for
                battle replay and a logic source for the race-control page.
              </p>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                That reuse is a key design strength: it makes the interface feel
                coherent while keeping the engineering source of truth anchored
                in the same pipeline.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                Module usage
              </p>

              <div className="mt-4 space-y-3">
                {logicItems.map((item) => (
                  <div
                    key={item}
                    className="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300"
                  >
                    {item}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}