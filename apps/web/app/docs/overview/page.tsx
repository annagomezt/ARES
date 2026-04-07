import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  Blocks,
  BrainCircuit,
  FileBarChart2,
  Flag,
  Radar,
  ShieldCheck,
  Workflow,
} from "lucide-react";

const pillars = [
  {
    title: "Strategy intelligence",
    description:
      "ARES V6 reads exported simulation outputs and transforms them into a cleaner strategy interface focused on pit timing, recommendation, tyre guidance and risk.",
    icon: Flag,
  },
  {
    title: "Comparison layer",
    description:
      "The compare flow allows driver-vs-driver reading from the same round, exposing recommendation differences, score interpretation and race outcome context.",
    icon: BrainCircuit,
  },
  {
    title: "Replay environment",
    description:
      "Battle and race control pages translate simulation outputs into visual replay logic, including tyre wear, pit stops, neutralizations and leaderboard flow.",
    icon: Radar,
  },
  {
    title: "Technical evidence",
    description:
      "The documentation and reports layer supports academic explanation, architecture reading and evidence presentation for the TCC.",
    icon: FileBarChart2,
  },
];

const stackItems = [
  "Stable simulation core",
  "Exported final reports",
  "Dashboard interface",
  "Compare and battle layer",
  "Race control replay",
  "Documentation support",
];

const flow = [
  "Run generation",
  "Exported report reading",
  "Strategy interpretation",
  "Visual interface layer",
  "Comparison and replay",
  "Technical documentation",
];

export default function DocsOverviewPage() {
  return (
    <main className="min-h-screen px-6 pb-20 pt-12 text-white">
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
                  Overview
                </span>
              </div>

              <p className="mt-6 text-xs uppercase tracking-[0.35em] text-orange-400">
                Docs / Overview
              </p>

              <h1 className="mt-5 text-5xl font-semibold tracking-tight sm:text-7xl">
                ARES V6
                <span className="block text-zinc-500">
                  project overview
                </span>
              </h1>

              <p className="mt-6 max-w-3xl text-lg leading-8 text-zinc-300">
                ARES V6 is the premium interface layer built to present race
                strategy outputs, comparison logic, visual replay and technical
                evidence on top of the project’s exported simulation core.
              </p>

              <div className="mt-8 flex flex-wrap gap-4">
                <Link
                  href="/docs/architecture"
                  className="inline-flex items-center gap-2 rounded-full bg-orange-500 px-6 py-3 text-sm font-medium text-black transition hover:bg-orange-400"
                >
                  Open architecture
                  <ArrowRight size={16} />
                </Link>

                <Link
                  href="/dashboard"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Open dashboard
                </Link>

                <Link
                  href="/compare"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Open compare
                </Link>
              </div>
            </div>

            <div className="rounded-[2rem] border border-white/10 bg-black/20 p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                    System snapshot
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold">
                    Product layer
                  </h2>
                </div>

                <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                  Active
                </div>
              </div>

              <div className="mt-6 space-y-3">
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <Workflow size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Foundation
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Exported simulation outputs
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Reports, figures and run metadata power the interface layer.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <Blocks size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Modules
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Dashboard · Compare · Race
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Multiple views built for reading, comparing and replaying
                    strategy outputs.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <ShieldCheck size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Academic support
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    TCC documentation
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    The product is also structured to help explain the project
                    clearly in an academic context.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 xl:grid-cols-4">
          {pillars.map((item) => {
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
          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_320px] lg:items-start">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Purpose
              </p>

              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                Built to turn engineering outputs
                <span className="block text-zinc-500">
                  into readable product decisions.
                </span>
              </h2>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                The goal of ARES V6 is not to replace the simulation core, but to
                present its outputs in a more usable and visual way. Instead of
                reading only raw exported artifacts, the user can navigate
                through strategy summaries, driver comparisons, battle replays,
                multi-car race flow and supporting documentation in a single
                premium interface.
              </p>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                In practice, the system acts as a presentation and interpretation
                layer: it consumes previously generated reports, extracts
                important values and reorganizes them into a format that is more
                suitable for analysis, storytelling and academic explanation.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                System stack
              </p>

              <div className="mt-4 space-y-3">
                {stackItems.map((item) => (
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

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <div className="grid gap-8 lg:grid-cols-[320px_minmax(0,1fr)] lg:items-start">
            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                Interface flow
              </p>

              <div className="mt-4 space-y-3">
                {flow.map((item, index) => (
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
                Reading logic
              </p>

              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                From run export
                <span className="block text-zinc-500">
                  to visual interpretation.
                </span>
              </h2>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                The platform starts from exported run data generated by the
                underlying ARES process. Those outputs already contain the core
                strategy evidence, such as recommended strategy, timing
                distributions, pit optimization and tyre planning. ARES V6 then
                consumes that material and presents it through purpose-built
                modules.
              </p>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                The dashboard emphasizes clarity, the compare page emphasizes
                contrast between drivers, the battle page emphasizes duel
                readability and the race control page emphasizes event flow. The
                docs layer closes the loop by explaining how all those parts fit
                together from a technical perspective.
              </p>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}