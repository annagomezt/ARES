import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  Boxes,
  Brush,
  CircleDot,
  GitCompare,
  LayoutDashboard,
  MonitorSmartphone,
  Radar,
  Sparkles,
  Workflow,
} from "lucide-react";

const frontendModules = [
  {
    title: "Home",
    description:
      "Acts as the premium entry layer of the product, presenting the system, quick access points and module overview in a more polished interface.",
    icon: Sparkles,
  },
  {
    title: "Dashboard",
    description:
      "Transforms exported strategy evidence into a direct reading surface focused on pit timing, recommendation, risk and tyre planning.",
    icon: LayoutDashboard,
  },
  {
    title: "Compare",
    description:
      "Creates a head-to-head interpretation layer by reading two exported runs and exposing differences through a more competitive visual structure.",
    icon: GitCompare,
  },
  {
    title: "Race",
    description:
      "Extends the product into a control-room experience, with multiple cars, tyre wear, pit behavior, safety car logic and live flow rendering.",
    icon: Radar,
  },
];

const uiPrinciples = [
  "Premium dark interface",
  "Large rounded cards",
  "Soft glass-like surfaces",
  "Orange highlight language",
  "Readable hierarchy",
  "Module consistency",
];

const implementationAreas = [
  {
    eyebrow: "Structure",
    title: "Page composition",
    description:
      "Each view is built around a hero section, operational cards and interpretation panels, keeping a consistent narrative across the product.",
    icon: Boxes,
  },
  {
    eyebrow: "Visuals",
    title: "Design language",
    description:
      "The frontend uses a dark premium palette, orange highlights, rounded geometry, layered surfaces and soft contrast to reinforce a motorsport-inspired product identity.",
    icon: Brush,
  },
  {
    eyebrow: "Logic",
    title: "UI state interpretation",
    description:
      "Frontend components do not invent engineering outputs. They interpret exported values and turn them into readable cards, summaries and replay states.",
    icon: Workflow,
  },
  {
    eyebrow: "Responsiveness",
    title: "Adaptive layout",
    description:
      "The product is designed to remain readable across different screen sizes, balancing compact cards with broader technical sections.",
    icon: MonitorSmartphone,
  },
];

const moduleUsage = [
  "Home introduces the product and its modules.",
  "Dashboard emphasizes direct strategy reading.",
  "Compare emphasizes contrast between drivers.",
  "Battle emphasizes duel replay and tyre interpretation.",
  "Race emphasizes multi-car event flow.",
  "Docs emphasize explanation and academic support.",
];

export default function DocsFrontendPage() {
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
                  Frontend
                </span>
              </div>

              <p className="mt-6 text-xs uppercase tracking-[0.35em] text-orange-400">
                Docs / Frontend
              </p>

              <h1 className="mt-5 text-5xl font-semibold tracking-tight sm:text-7xl">
                Frontend
                <span className="block text-zinc-500">interface layer</span>
              </h1>

              <p className="mt-6 max-w-3xl text-lg leading-8 text-zinc-300">
                The ARES V6 frontend is the presentation environment responsible
                for transforming exported engineering outputs into a readable,
                polished and premium motorsport-oriented product interface.
              </p>

              <div className="mt-8 flex flex-wrap gap-4">
                <Link
                  href="/dashboard"
                  className="inline-flex items-center gap-2 rounded-full bg-orange-500 px-6 py-3 text-sm font-medium text-black transition hover:bg-orange-400"
                >
                  Open dashboard
                  <ArrowRight size={16} />
                </Link>

                <Link
                  href="/compare"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Open compare
                </Link>

                <Link
                  href="/race"
                  className="rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-white transition hover:bg-white/5"
                >
                  Open race
                </Link>
              </div>
            </div>

            <div className="rounded-[2rem] border border-white/10 bg-black/20 p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-orange-400">
                    Frontend snapshot
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold">
                    Product experience
                  </h2>
                </div>

                <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                  Active
                </div>
              </div>

              <div className="mt-6 space-y-3">
                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <LayoutDashboard size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Interface mode
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Premium dashboard layer
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Built for clarity, presentation and decision support.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <CircleDot size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Visual language
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Dark premium design
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Rounded cards, contrast hierarchy and orange accents.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                  <div className="flex items-center gap-3">
                    <Workflow size={16} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Rendering logic
                    </p>
                  </div>
                  <p className="mt-3 text-lg font-semibold text-white">
                    Evidence-driven UI
                  </p>
                  <p className="mt-2 text-sm text-zinc-400">
                    Pages interpret outputs instead of inventing them.
                  </p>
                </div>
              </div>

              <div className="mt-6 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
                <p className="text-sm font-medium text-zinc-200">
                  UI principles
                </p>

                <div className="mt-4 flex flex-wrap gap-2">
                  {uiPrinciples.map((item) => (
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
          {frontendModules.map((item) => {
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
                Frontend usage
              </p>

              <div className="mt-4 space-y-3">
                {moduleUsage.map((item, index) => (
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
                Interface strategy
              </p>

              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                A product layer focused on
                <span className="block text-zinc-500">
                  readability and perception.
                </span>
              </h2>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                The frontend is responsible for organizing complex strategy data
                into accessible visual patterns. Instead of exposing raw evidence
                only as plain files, the interface distributes that information
                across modules with different purposes: reading, comparison,
                replay and documentation.
              </p>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                This means the product layer does more than display numbers. It
                establishes hierarchy, interaction, visual emphasis and reading
                order, which makes the strategy outputs easier to interpret in
                both technical and presentation contexts.
              </p>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 xl:grid-cols-4">
          {implementationAreas.map((item) => {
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
                Product consistency
              </p>
              <h2 className="mt-4 text-3xl font-semibold sm:text-5xl">
                One design language,
                <span className="block text-zinc-500">
                  several technical surfaces.
                </span>
              </h2>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                Even though each module serves a different purpose, the frontend
                keeps a common identity: dark premium surfaces, rounded cards,
                orange signal color, dense but readable technical sections and a
                consistent sense of structure. This consistency makes the system
                feel like one product instead of disconnected pages.
              </p>

              <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-300">
                In academic terms, the frontend is also part of the engineering
                communication strategy. It helps present outputs clearly,
                reinforces the credibility of the system and improves how the
                project is perceived during explanation and demonstration.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-5">
              <p className="text-sm font-medium text-zinc-200">
                Related pages
              </p>

              <div className="mt-4 space-y-3">
                <Link
                  href="/"
                  className="block rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300 transition hover:bg-white/[0.06]"
                >
                  Home
                </Link>
                <Link
                  href="/dashboard"
                  className="block rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300 transition hover:bg-white/[0.06]"
                >
                  Dashboard
                </Link>
                <Link
                  href="/compare"
                  className="block rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300 transition hover:bg-white/[0.06]"
                >
                  Compare
                </Link>
                <Link
                  href="/race"
                  className="block rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-300 transition hover:bg-white/[0.06]"
                >
                  Race
                </Link>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}