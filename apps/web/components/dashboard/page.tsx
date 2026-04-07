import Image from "next/image";
import Link from "next/link";
import {
  CalendarDays,
  Flag,
  TriangleAlert,
  Gauge,
  CircleDot,
  GitCompare,
} from "lucide-react";
import {
  formatSeconds,
  formatStrategyName,
  getAvailableDrivers,
  getAvailableRounds,
  getAvailableSeasons,
  getRiskSpread,
  getRunsIndex,
  getStaticReportByPath,
  getTyrePlanLabel,
} from "@/lib/report";
import { DriverCard } from "@/components/dashboard/DriverCard";

type DashboardPageProps = {
  searchParams?: Promise<{
    season?: string;
    round?: string;
    driver?: string;
  }>;
};

export default async function DashboardPage({ searchParams }: DashboardPageProps) {
  const params = (await searchParams) ?? {};
  const index = await getRunsIndex();

  const seasons = getAvailableSeasons(index);
  const selectedSeason = params.season ?? seasons[seasons.length - 1] ?? "2025";

  const rounds = getAvailableRounds(index, selectedSeason);
  const selectedRound = params.round ?? rounds[0] ?? "1";

  const availableRuns = getAvailableDrivers(index, selectedSeason, selectedRound);

  const selectedRun =
    availableRuns.find((run) => run.driver_id === params.driver) ?? availableRuns[0];

  if (!selectedRun) {
    return (
      <main className="min-h-screen px-6 py-20 text-white">
        <div className="mx-auto max-w-7xl rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <p className="text-sm text-zinc-400">
            No runs found for the selected season and round.
          </p>
        </div>
      </main>
    );
  }

  const report = await getStaticReportByPath(selectedRun.path);

  const selectedDriverMeta =
  availableRuns.find((run) => run.driver_id === selectedRun.driver_id) ?? selectedRun;

  const recommendedStrategy = formatStrategyName(report.simulation.recommended_strategy);
  const bestPit = report.simulation.pit_optimizer?.best_pit_lap;
  const pitWindow = report.simulation.pit_optimizer?.window;

  const topResult = report.simulation.top3?.[0];
  const p50 = topResult?.p50;
  const p90 = topResult?.p90;
  const riskSpread = getRiskSpread(report);

  const season = report.dataset.parameters?.season ?? "N/A";
  const round = report.dataset.parameters?.round ?? "N/A";
  const driver = report.dataset.parameters?.driver_id ?? "N/A";
  const tyrePlan = getTyrePlanLabel(report);

  const briefingCards = [
    {
      title: "Recommended Strategy",
      value: recommendedStrategy,
      subtitle: "Nominal scenario",
      icon: Flag,
    },
    {
      title: "Best Pit Lap",
      value: bestPit ? `Lap ${bestPit}` : "N/A",
      subtitle:
        pitWindow?.start !== undefined && pitWindow?.end !== undefined
          ? `Window ${pitWindow.start}–${pitWindow.end}`
          : "Window unavailable",
      icon: CalendarDays,
    },
    {
      title: "p50 / p90",
      value: `${formatSeconds(p50)} / ${formatSeconds(p90)}`,
      subtitle: "Median vs tail",
      icon: Gauge,
    },
    {
      title: "Risk Spread",
      value: formatSeconds(riskSpread),
      subtitle: "p90 - p50",
      icon: TriangleAlert,
    },
  ];

  const quickStats = [
    { label: "Season", value: String(season) },
    { label: "Round", value: `R${round}` },
    { label: "Driver", value: String(driver) },
    { label: "Tyre Plan", value: tyrePlan },
  ];

  return (
    <main className="min-h-screen px-6 pb-20 pt-10 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Race briefing
          </p>

          <div className="mt-4 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-3xl">
              <h1 className="text-4xl font-semibold tracking-tight sm:text-6xl">
                Strategy dashboard,
                <span className="block text-zinc-500">rebuilt for clarity.</span>
              </h1>

              <p className="mt-5 max-w-2xl text-base leading-7 text-zinc-300 sm:text-lg">
                Read recommendation, pace distribution, pit timing and risk in a
                cleaner high-performance interface designed for decision support.
              </p>
            </div>

            <div className="flex flex-wrap gap-3">
              <Link
                href={`/compare?season=${season}&round=${round}&a=${driver}`}
                className="rounded-full border border-orange-500/25 bg-orange-500/10 px-5 py-3 text-sm text-orange-100 transition hover:border-orange-400/50 hover:bg-orange-500/15"
              >
                Compare runs
              </Link>

              <Link
                href="/battle"
                className="rounded-full border border-white/10 px-5 py-3 text-sm text-zinc-100 transition hover:border-white/20 hover:bg-white/5"
              >
                Open battle replay
              </Link>
            </div>
          </div>

          <div className="mt-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {quickStats.map((stat) => (
              <div
                key={stat.label}
                className="rounded-2xl border border-white/10 bg-black/20 p-4"
              >
                <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
                  {stat.label}
                </p>
                <p className="mt-3 text-xl font-semibold">{stat.value}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Run selection
          </p>
          <h2 className="mt-3 text-3xl font-semibold">Available drivers</h2>
          <p className="mt-3 text-zinc-400">
            Choose a season, then a round, then open one of the exported driver runs below.
          </p>

          <div className="mt-4 inline-flex rounded-full border border-white/10 bg-black/20 px-4 py-2 text-sm text-zinc-300">
            Active selection: {selectedSeason} · R{selectedRound} · {String(driver)}
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            {seasons.map((s) => (
              <Link
                key={s}
                href={`/dashboard?season=${s}`}
                className={`rounded-full border px-4 py-2 text-sm transition ${
                  s === selectedSeason
                    ? "border-orange-400 bg-orange-500/10 text-orange-100"
                    : "border-white/10 text-zinc-300 hover:bg-white/5"
                }`}
              >
                {s}
              </Link>
            ))}
          </div>

          <div className="mt-4 flex flex-wrap gap-3">
            {rounds.map((r) => (
              <Link
                key={r}
                href={`/dashboard?season=${selectedSeason}&round=${r}`}
                className={`rounded-full border px-4 py-2 text-sm transition ${
                  r === selectedRound
                    ? "border-orange-400 bg-orange-500/10 text-orange-100"
                    : "border-white/10 text-zinc-300 hover:bg-white/5"
                }`}
              >
                R{r}
              </Link>
            ))}
          </div>

          <div className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {availableRuns.map((run) => (
              <DriverCard
                key={`${run.season}-${run.round}-${run.driver_id}`}
                run={run}
                isSelected={run.driver_id === selectedRun.driver_id}
              />
            ))}
          </div>
        </section>

        <section className="mt-8 grid gap-8 xl:grid-cols-[0.38fr_0.62fr]">
          <aside className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
            <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
              Inputs
            </p>
            <h2 className="mt-3 text-2xl font-semibold">Selected run</h2>
            <p className="mt-3 text-sm leading-7 text-zinc-400">
              This panel reflects the currently selected exported run, including season,
              round, driver and Monte Carlo configuration.
            </p>

            <div className="mt-6 space-y-4">
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <label className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                  Season
                </label>
                <div className="mt-3 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200">
                  {season}
                </div>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <label className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                  Round
                </label>
                <div className="mt-3 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200">
                  R{round}
                </div>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <label className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                  Driver
                </label>
                <div className="mt-3 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200">
                  {driver}
                </div>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <label className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                  Monte Carlo
                </label>
                <div className="mt-3 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200">
                  N = {report.simulation.N ?? "N/A"} · Seed = {report.simulation.seed ?? "N/A"} · α = {report.simulation.alpha ?? "N/A"}
                </div>
              </div>

              <button className="mt-2 w-full rounded-full bg-orange-500 px-5 py-3 text-sm font-medium text-black transition hover:bg-orange-400">
                Run ARES
              </button>
            </div>
          </aside>

          <div className="space-y-8">
            <section className="grid gap-4 sm:grid-cols-2 2xl:grid-cols-4">
              {briefingCards.map((card) => {
                const Icon = card.icon;

                return (
                  <div
                    key={card.title}
                    className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                          {card.title}
                        </p>
                        <p className="mt-4 text-2xl font-semibold leading-tight">
                          {card.value}
                        </p>
                        <p className="mt-3 text-sm text-zinc-400">{card.subtitle}</p>
                      </div>

                      <div className="rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                        <Icon size={20} />
                      </div>
                    </div>
                  </div>
                );
              })}
            </section>

            <section className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                    Briefing
                  </p>
                  <h2 className="mt-2 text-2xl font-semibold">
                    Recommendation summary
                  </h2>
                </div>

                <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                  Scenario validated
                </div>
              </div>

              <div className="mt-6 grid gap-4 lg:grid-cols-3">
                <div className="rounded-2xl border border-white/10 bg-black/20 p-5 lg:col-span-2">
                  <div className="flex items-center gap-3">
                    <CircleDot size={18} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">Selected outcome</p>
                  </div>

                  <p className="mt-4 text-lg leading-8 text-zinc-300">
                    For this selected case, the system recommends{" "}
                    <span className="font-semibold text-white">{recommendedStrategy}</span>
                    {bestPit ? (
                      <>
                        {" "}with pit on lap{" "}
                        <span className="font-semibold text-white">{bestPit}</span>
                      </>
                    ) : null}
                    , with tyre plan{" "}
                    <span className="font-semibold text-white">{tyrePlan}</span>,
                    based on the current simulation output and nominal scenario ranking.
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-5">
                  <p className="text-sm font-medium text-zinc-200">Quick actions</p>

                  <div className="mt-4 space-y-3">
                    <Link
                      href={`/compare?season=${season}&round=${round}&a=${driver}`}
                      className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200 transition hover:bg-white/[0.06]"
                    >
                      <GitCompare size={16} />
                      Compare this run
                    </Link>

                    <Link
                      href="/docs"
                      className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200 transition hover:bg-white/[0.06]"
                    >
                      <CircleDot size={16} />
                      Open technical notes
                    </Link>
                  </div>
                </div>
              </div>
            </section>

            <section className="grid gap-4 lg:grid-cols-2">
              <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
                <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                  Monte Carlo
                </p>
                <h3 className="mt-2 text-2xl font-semibold">Distribution panel</h3>

                <div className="mt-6 overflow-hidden rounded-[1.5rem] border border-white/10 bg-black/20">
                  <Image
                    src={`${selectedRun.path}/mc_hist.png`}
                    alt="Monte Carlo histogram"
                    width={1200}
                    height={800}
                    className="h-auto w-full"
                  />
                </div>

                <div className="mt-4 overflow-hidden rounded-[1.5rem] border border-white/10 bg-black/20">
                  <Image
                    src={`${selectedRun.path}/mc_box.png`}
                    alt="Monte Carlo boxplot"
                    width={1200}
                    height={800}
                    className="h-auto w-full"
                  />
                </div>
              </div>

              <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
                <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                  Pit optimizer
                </p>
                <h3 className="mt-2 text-2xl font-semibold">Pit window evidence</h3>

                <div className="mt-6 overflow-hidden rounded-[1.5rem] border border-white/10 bg-black/20">
                  <Image
                    src={`${selectedRun.path}/pit_optimizer_score.png`}
                    alt="Pit optimizer score"
                    width={1200}
                    height={800}
                    className="h-auto w-full"
                  />
                </div>
              </div>
            </section>
          </div>
        </section>
      </div>
    </main>
  );
}