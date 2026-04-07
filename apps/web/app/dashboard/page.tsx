export const dynamic = "force-dynamic";
export const revalidate = 0;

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
import { getDriverMeta } from "@/lib/drivers";
import {
  formatSeconds,
  formatStrategyName,
  getPitWindow,
  getRiskSpread,
  getRunsIndex,
  getStaticReportByPath,
  getTyrePlanLabel,
} from "@/lib/report";
import { DashboardSelectionPanel } from "@/components/dashboard/DashboardSelectionPanel";
import {
  AVAILABLE_ROUNDS,
  AVAILABLE_SEASONS,
  getCatalogDriversBySeason,
} from "@/lib/catalog";

type DashboardPageProps = {
  searchParams?: Promise<{
    season?: string;
    round?: string;
    driver?: string;
  }>;
};

export default async function DashboardPage({
  searchParams,
}: DashboardPageProps) {
  const params = (await searchParams) ?? {};
  const index = await getRunsIndex();

  const seasons = AVAILABLE_SEASONS;
  const rounds = AVAILABLE_ROUNDS;

  const selectedSeason = params.season ?? "2026";
  const selectedRound = params.round ?? "1";

  const catalogDrivers = getCatalogDriversBySeason(selectedSeason);

  const availableRuns = index.runs.filter(
    (run) =>
      String(run.season) === selectedSeason &&
      String(run.round) === selectedRound
  );

  const driverOptions = catalogDrivers.map((driver) => {
    const availableRun = availableRuns.find((run) => run.driver_id === driver.id);

    return {
      driver_id: driver.id,
      label: driver.label,
      available: Boolean(availableRun),
      run: availableRun,
    };
  });

  const selectedDriver =
    params.driver ?? driverOptions[0]?.driver_id ?? "norris";

  const selectedDriverOption =
    driverOptions.find((driver) => driver.driver_id === selectedDriver) ??
    driverOptions[0];

  const selectedRun = selectedDriverOption?.run;
  const selectedDriverAvailable = Boolean(selectedRun);
  const selectedDriverMeta = getDriverMeta(selectedDriver);

  const mappedDrivers = driverOptions.map((d) => {
    const meta = getDriverMeta(d.driver_id);

    return {
      driver_id: d.driver_id,
      label: d.label,
      available: d.available,
      team: meta?.team ?? "",
      color: meta?.color ?? "#ffffff",
      image: meta?.image,
      initials: meta?.initials ?? d.label.slice(0, 2).toUpperCase(),
    };
  });

  if (!selectedRun) {
    return (
      <main className="px-6 pb-20 pt-10 text-white">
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
            </div>
          </section>

          <section className="mt-8 grid gap-6 xl:grid-cols-[340px_minmax(0,1fr)]">
            <div className="xl:sticky xl:top-6 xl:self-start">
              <DashboardSelectionPanel
                seasons={seasons}
                rounds={rounds}
                drivers={mappedDrivers}
                selectedSeason={selectedSeason}
                selectedRound={selectedRound}
                selectedDriver={selectedDriver}
                monteCarloLabel="N = 20000 · Seed = 42 · α = 0.35"
                selectedDriverAvailable={selectedDriverAvailable}
              />
            </div>

            <div className="space-y-6">
              <section className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                      Selected case
                    </p>
                    <h2 className="mt-2 text-2xl font-semibold">
                      Ready for generation
                    </h2>
                  </div>

                  <div className="rounded-full border border-yellow-500/20 bg-yellow-500/10 px-4 py-2 text-sm text-yellow-300">
                    Awaiting export
                  </div>
                </div>

                <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                  <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                    <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
                      Season
                    </p>
                    <p className="mt-3 text-xl font-semibold">{selectedSeason}</p>
                  </div>

                  <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                    <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
                      Race
                    </p>
                    <p className="mt-3 text-xl font-semibold">R{selectedRound}</p>
                  </div>

                  <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                    <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
                      Driver
                    </p>
                    <p className="mt-3 text-xl font-semibold">
                      {selectedDriverMeta?.name ?? selectedDriver}
                    </p>
                  </div>

                  <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                    <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
                      Status
                    </p>
                    <p className="mt-3 text-xl font-semibold">Not generated yet</p>
                  </div>
                </div>

                <div className="mt-6 rounded-[1.5rem] border border-white/10 bg-black/20 p-6">
                  <p className="text-lg leading-8 text-zinc-300">
                    This selection is available in the dashboard catalog, but there
                    is no exported run yet. Use{" "}
                    <span className="font-semibold text-white">Run ARES</span> on
                    the left to generate the case and unlock the full briefing,
                    Compare and Battle.
                  </p>
                </div>
              </section>
            </div>
          </section>
        </div>
      </main>
    );
  }

  const report = await getStaticReportByPath(selectedRun.path);
  const meta = getDriverMeta(selectedRun.driver_id);

  const recommendedStrategy = formatStrategyName(
    report.simulation.recommended_strategy
  );

  const bestPit = report.simulation.pit_optimizer?.best_pit_lap;
  const pitWindow = getPitWindow(report);

  const topResult = report.simulation.top3?.[0];
  const topStrategies = report.simulation.top3?.slice(0, 3) ?? [];

  const p50 = topResult?.p50;
  const p90 = topResult?.p90;
  const riskSpread = getRiskSpread(report);

  const season = report.dataset.parameters?.season ?? "N/A";
  const round = report.dataset.parameters?.round ?? "N/A";
  const driver =
    meta?.name ?? String(report.dataset.parameters?.driver_id ?? "N/A");
  const tyrePlan = getTyrePlanLabel(report);

  const tyreAdvisor = report.simulation.tyre_plan;
  const tyreNotes = tyreAdvisor?.notes ?? [];
  const tyreStartCompound = tyreAdvisor?.start_compound ?? "N/A";
  const tyreSecondCompound = tyreAdvisor?.stints?.[1]?.compound ?? "N/A";
  const tyreReferenceLap = tyreAdvisor?.pit_reference?.best_pit_lap;
  const tyreReferenceWindow = tyreAdvisor?.pit_reference?.window;

  const quickStats = [
    { label: "Season", value: String(season) },
    { label: "Race", value: `R${round}` },
    { label: "Driver", value: driver },
    { label: "Tyre Plan", value: tyrePlan },
  ];

  return (
    <main className="px-6 pb-20 pt-10 text-white">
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
                href={`/compare?season=${season}&round=${round}&a=${selectedRun.driver_id}`}
                className="rounded-full border border-orange-500/25 bg-orange-500/10 px-5 py-3 text-sm text-orange-100 transition hover:border-orange-400/50 hover:bg-orange-500/15"
              >
                Compare runs
              </Link>

              <Link
                href={`/battle?season=${season}&round=${round}&a=${selectedRun.driver_id}`}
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

        <section className="mt-8 grid gap-6 xl:grid-cols-[340px_minmax(0,1fr)]">
          <div className="xl:sticky xl:top-6 xl:self-start">
            <DashboardSelectionPanel
              seasons={seasons}
              rounds={rounds}
              drivers={mappedDrivers}
              selectedSeason={selectedSeason}
              selectedRound={selectedRound}
              selectedDriver={selectedDriver}
              monteCarloLabel={`N = ${report.simulation.N ?? "N/A"} · Seed = ${
                report.simulation.seed ?? "N/A"
              } · α = ${report.simulation.alpha ?? "N/A"}`}
              selectedDriverAvailable={selectedDriverAvailable}
            />
          </div>

          <div className="space-y-6">
            <section className="grid gap-4 lg:grid-cols-2 2xl:grid-cols-12">
              <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5 2xl:col-span-4">
                <div className="flex min-h-[168px] flex-col justify-between">
                  <div className="flex items-start justify-between gap-4">
                    <p className="text-xs uppercase tracking-[0.15em] text-zinc-500">
                      Recommended strategy
                    </p>

                    <div className="shrink-0 rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                      <Flag size={20} />
                    </div>
                  </div>

                  <div>
                    <p className="mt-5 break-words text-[1.65rem] font-semibold leading-tight xl:text-[1.8rem]">
                      {recommendedStrategy}
                    </p>
                    <p className="mt-4 text-sm text-zinc-400">Nominal scenario</p>
                  </div>
                </div>
              </div>

              <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5 2xl:col-span-3">
                <div className="flex min-h-[168px] flex-col justify-between">
                  <div className="flex items-start justify-between gap-4">
                    <p className="text-xs uppercase tracking-[0.15em] text-zinc-500">
                      Best pit lap
                    </p>

                    <div className="shrink-0 rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                      <CalendarDays size={20} />
                    </div>
                  </div>

                  <div>
                    <p className="mt-5 text-[1.65rem] font-semibold leading-tight xl:text-[1.8rem]">
                      {bestPit ? `Lap ${bestPit}` : "N/A"}
                    </p>
                    <p className="mt-4 text-sm text-zinc-400">
                      {pitWindow === "N/A" ? "Window unavailable" : `Window ${pitWindow}`}
                    </p>
                  </div>
                </div>
              </div>

              <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5 2xl:col-span-3">
                <div className="flex min-h-[168px] flex-col justify-between">
                  <div className="flex items-start justify-between gap-4">
                    <p className="text-xs uppercase tracking-[0.15em] text-zinc-500">
                      p50
                    </p>

                    <div className="shrink-0 rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                      <Gauge size={20} />
                    </div>
                  </div>

                  <div>
                    <p className="mt-5 text-[1.72rem] font-semibold leading-tight xl:text-[1.9rem]">
                      {formatSeconds(p50)}
                    </p>
                    <p className="mt-4 text-sm text-zinc-400">Median</p>
                  </div>
                </div>
              </div>

              <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5 2xl:col-span-2">
                <div className="flex min-h-[168px] flex-col justify-between">
                  <div className="flex items-start justify-between gap-4">
                    <p className="text-xs uppercase tracking-[0.14em] text-zinc-500">
                      Risk
                    </p>

                    <div className="shrink-0 rounded-2xl border border-orange-500/20 bg-orange-500/10 p-3 text-orange-300">
                      <TriangleAlert size={20} />
                    </div>
                  </div>

                  <div>
                    <p className="mt-5 text-[1.55rem] font-semibold leading-tight xl:text-[1.72rem]">
                      {formatSeconds(riskSpread)}
                    </p>
                    <p className="mt-4 text-sm text-zinc-400">Spread</p>
                  </div>
                </div>
              </div>
            </section>

            <section className="grid gap-6 2xl:grid-cols-[minmax(0,1.45fr)_360px]">
              <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                      Briefing
                    </p>
                    <h2 className="mt-2 text-[2rem] font-semibold leading-tight">
                      Recommendation summary
                    </h2>
                  </div>

                  <div className="rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300">
                    Scenario validated
                  </div>
                </div>

                <div className="mt-6 rounded-2xl border border-white/10 bg-black/20 p-5">
                  <div className="flex items-center gap-3">
                    <CircleDot size={18} className="text-orange-300" />
                    <p className="text-sm font-medium text-zinc-200">
                      Selected outcome
                    </p>
                  </div>

                  <p className="mt-4 text-lg leading-8 text-zinc-300">
                    For this selected case, the system recommends{" "}
                    <span className="font-semibold text-white">
                      {recommendedStrategy}
                    </span>
                    {bestPit ? (
                      <>
                        {" "}
                        with pit on lap{" "}
                        <span className="font-semibold text-white">{bestPit}</span>
                      </>
                    ) : null}
                    , with tyre plan{" "}
                    <span className="font-semibold text-white">{tyrePlan}</span>,
                    based on the current simulation output and nominal scenario
                    ranking.
                  </p>
                </div>

                {topStrategies.length > 0 ? (
                  <div
                    className={`mt-4 grid gap-3 ${
                      topStrategies.length === 1
                        ? "md:grid-cols-1"
                        : topStrategies.length === 2
                        ? "md:grid-cols-2"
                        : "md:grid-cols-3"
                    }`}
                  >
                    {topStrategies.map((item, index) => (
                      <div
                        key={`${item.strategy}-${index}`}
                        className="rounded-2xl border border-white/10 bg-black/20 p-4"
                      >
                        <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
                          Top {index + 1}
                        </p>
                        <p className="mt-2 text-sm font-semibold text-white">
                          {formatStrategyName(item.strategy)}
                        </p>
                        <div className="mt-3 space-y-1 text-xs text-zinc-400">
                          <p>
                            Score:{" "}
                            <span className="text-zinc-200">
                              {item.score.toFixed(2)}
                            </span>
                          </p>
                          <p>
                            p50:{" "}
                            <span className="text-zinc-200">
                              {formatSeconds(item.p50)}
                            </span>
                          </p>
                          <p>
                            p90:{" "}
                            <span className="text-zinc-200">
                              {formatSeconds(item.p90)}
                            </span>
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : null}
              </div>

              <div className="space-y-6">
                <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-5">
                  <p className="text-sm font-medium text-zinc-200">
                    Quick actions
                  </p>

                  <div className="mt-4 space-y-3">
                    <Link
                      href={`/compare?season=${season}&round=${round}&a=${selectedRun.driver_id}`}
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

                <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-5">
                  <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                    Tyre advisor
                  </p>
                  <h3 className="mt-2 text-xl font-semibold">
                    Compound guidance
                  </h3>

                  <div className="mt-5 grid grid-cols-2 gap-3">
                    <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                      <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                        Start
                      </p>
                      <p className="mt-3 text-[1.7rem] font-semibold text-white">
                        {tyreStartCompound}
                      </p>
                    </div>

                    <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                      <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                        Stint 2
                      </p>
                      <p className="mt-3 text-[1.7rem] font-semibold text-white">
                        {tyreSecondCompound}
                      </p>
                    </div>

                    <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                      <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                        Pit
                      </p>
                      <p className="mt-3 text-[1.7rem] font-semibold text-white">
                        {tyreReferenceLap ? `Lap ${tyreReferenceLap}` : "N/A"}
                      </p>
                    </div>

                    <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                      <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                        Window
                      </p>
                      <p className="mt-3 text-[1.7rem] font-semibold text-white">
                        {tyreReferenceWindow?.start !== undefined &&
                        tyreReferenceWindow?.end !== undefined
                          ? `${tyreReferenceWindow.start}–${tyreReferenceWindow.end}`
                          : "N/A"}
                      </p>
                    </div>
                  </div>

                  <div className="mt-4 rounded-2xl border border-white/10 bg-black/20 p-4">
                    <p className="text-sm font-medium text-zinc-200">
                      Advisor notes
                    </p>

                    {tyreNotes.length > 0 ? (
                      <ul className="mt-3 space-y-3 text-sm leading-7 text-zinc-300">
                        {tyreNotes.slice(0, 3).map((note, index) => (
                          <li key={`${note}-${index}`} className="flex gap-3">
                            <span className="mt-[7px] h-1.5 w-1.5 rounded-full bg-orange-400" />
                            <span>{note}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="mt-3 text-sm text-zinc-400">
                        No additional tyre notes available for this run.
                      </p>
                    )}
                  </div>
                </div>
              </div>
            </section>

            <section className="grid gap-4 xl:grid-cols-2">
              <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
                <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                  Monte Carlo
                </p>
                <h3 className="mt-2 text-2xl font-semibold">
                  Distribution panel
                </h3>

                <div className="mt-6 space-y-4">
                  <div className="overflow-hidden rounded-[1.5rem] border border-white/10 bg-black/20">
                    <Image
                      src={`${selectedRun.path}/mc_hist.png`}
                      alt="Monte Carlo histogram"
                      width={1200}
                      height={800}
                      className="h-auto w-full"
                    />
                  </div>

                  <div className="overflow-hidden rounded-[1.5rem] border border-white/10 bg-black/20">
                    <Image
                      src={`${selectedRun.path}/mc_box.png`}
                      alt="Monte Carlo boxplot"
                      width={1200}
                      height={800}
                      className="h-auto w-full"
                    />
                  </div>
                </div>
              </div>

              <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
                <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                  Pit optimizer
                </p>
                <h3 className="mt-2 text-2xl font-semibold">
                  Pit window evidence
                </h3>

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