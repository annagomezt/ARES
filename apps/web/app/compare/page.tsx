import Image from "next/image";
import Link from "next/link";
import {
  Trophy,
  Gauge,
  ShieldAlert,
  CircleDot,
  Swords,
  Activity,
} from "lucide-react";
import {
  formatSeconds,
  formatStrategyName,
  getAvailableRounds,
  getAvailableSeasons,
  getBestPit,
  getDriverName,
  getP50,
  getP90,
  getPitWindow,
  getRiskSpread,
  getRunsIndex,
  getScore,
  getStaticReportByPath,
  getTyrePlanLabel,
  getUniqueDriversForRound,
} from "@/lib/report";
import { getDriverMeta } from "@/lib/drivers";
import { CompareDriverCard } from "@/components/dashboard/CompareDriverCard";
import { CompareDriverSelect } from "@/components/dashboard/CompareDriverSelect";
import { getRoundDisplay } from "@/lib/catalog";

type ComparePageProps = {
  searchParams?: Promise<{
    season?: string;
    round?: string;
    a?: string;
    b?: string;
  }>;
};

function formatDelta(value?: number) {
  if (value === undefined || value === null || Number.isNaN(value)) return "N/A";
  const sign = value > 0 ? "+" : "";
  return `${sign}${value.toFixed(2)}`;
}

function getWinnerClass(metric: string, aRaw?: number, bRaw?: number) {
  const lowerIsBetterMetrics = ["Score", "p50", "p90", "Risk spread"];

  if (
    !lowerIsBetterMetrics.includes(metric) ||
    aRaw === undefined ||
    bRaw === undefined
  ) {
    return { a: "", b: "" };
  }

  if (aRaw === bRaw) {
    return {
      a: "bg-orange-500/10 text-orange-100",
      b: "bg-orange-500/10 text-orange-100",
    };
  }

  if (aRaw < bRaw) {
    return {
      a: "bg-emerald-500/10 text-emerald-200",
      b: "",
    };
  }

  return {
    a: "",
    b: "bg-emerald-500/10 text-emerald-200",
  };
}

function buildComparisonSummary({
  driverA,
  driverB,
  scoreA,
  scoreB,
  p50A,
  p50B,
  p90A,
  p90B,
  riskA,
  riskB,
}: {
  driverA: string;
  driverB: string;
  scoreA?: number;
  scoreB?: number;
  p50A?: number;
  p50B?: number;
  p90A?: number;
  p90B?: number;
  riskA?: number;
  riskB?: number;
}) {
  const aWins: string[] = [];
  const bWins: string[] = [];
  const ties: string[] = [];

  const metrics = [
    { label: "score", a: scoreA, b: scoreB },
    { label: "p50", a: p50A, b: p50B },
    { label: "p90", a: p90A, b: p90B },
    { label: "risk spread", a: riskA, b: riskB },
  ];

  for (const metric of metrics) {
    if (metric.a === undefined || metric.b === undefined) continue;

    if (metric.a === metric.b) {
      ties.push(metric.label);
    } else if (metric.a < metric.b) {
      aWins.push(metric.label);
    } else {
      bWins.push(metric.label);
    }
  }

  function joinLabels(items: string[]) {
    if (items.length === 0) return "";
    if (items.length === 1) return items[0];
    if (items.length === 2) return `${items[0]} and ${items[1]}`;
    return `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`;
  }

  if (aWins.length > bWins.length) {
    return `${driverA} leads this matchup on ${joinLabels(aWins)}${
      ties.length ? `, while ${joinLabels(ties)} remains tied` : ""
    }.`;
  }

  if (bWins.length > aWins.length) {
    return `${driverB} leads this matchup on ${joinLabels(bWins)}${
      ties.length ? `, while ${joinLabels(ties)} remains tied` : ""
    }.`;
  }

  if (aWins.length === 0 && bWins.length === 0 && ties.length > 0) {
    return `This matchup is currently level, with ${joinLabels(
      ties
    )} tied between ${driverA} and ${driverB}.`;
  }

  return `${driverA} and ${driverB} are closely matched, with ${driverA} ahead on ${joinLabels(
    aWins
  )} and ${driverB} ahead on ${joinLabels(bWins)}${
    ties.length ? `, while ${joinLabels(ties)} remains tied` : ""
  }.`;
}

function getMetricWinnerName(
  aName: string,
  bName: string,
  aValue?: number,
  bValue?: number
) {
  if (aValue === undefined || bValue === undefined) return "N/A";
  if (aValue === bValue) return "Tie";
  return aValue < bValue ? aName : bName;
}

function getOverallWinner({
  aName,
  bName,
  scoreA,
  scoreB,
  p50A,
  p50B,
  p90A,
  p90B,
  riskA,
  riskB,
}: {
  aName: string;
  bName: string;
  scoreA?: number;
  scoreB?: number;
  p50A?: number;
  p50B?: number;
  p90A?: number;
  p90B?: number;
  riskA?: number;
  riskB?: number;
}) {
  let aPoints = 0;
  let bPoints = 0;

  const metrics = [
    [scoreA, scoreB],
    [p50A, p50B],
    [p90A, p90B],
    [riskA, riskB],
  ] as const;

  for (const [a, b] of metrics) {
    if (a === undefined || b === undefined) continue;
    if (a < b) aPoints += 1;
    else if (b < a) bPoints += 1;
  }

  if (aPoints === bPoints) return "Tie";
  return aPoints > bPoints ? aName : bName;
}

function getBarWidths(a?: number, b?: number) {
  if (a === undefined || b === undefined) {
    return { aWidth: "50%", bWidth: "50%" };
  }

  if (a === b) {
    return { aWidth: "50%", bWidth: "50%" };
  }

  const max = Math.max(a, b);
  const aWidth = `${Math.max((a / max) * 100, 18)}%`;
  const bWidth = `${Math.max((b / max) * 100, 18)}%`;

  return { aWidth, bWidth };
}

export default async function ComparePage({ searchParams }: ComparePageProps) {
  const params = (await searchParams) ?? {};
  const index = await getRunsIndex();

  const seasons = getAvailableSeasons(index);
  const selectedSeason = params.season ?? seasons[seasons.length - 1] ?? "2025";

  const rounds = getAvailableRounds(index, selectedSeason);
  const selectedRound = params.round ?? rounds[0] ?? "1";

  const raceDisplay = getRoundDisplay(selectedSeason, selectedRound);

  const availableRuns = getUniqueDriversForRound(
    index,
    selectedSeason,
    selectedRound
  );

  if (availableRuns.length < 2) {
    return (
      <main className="px-6 py-20 text-white">
        <div className="mx-auto max-w-7xl rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <p className="text-sm text-zinc-400">
            Não há pilotos suficientes para comparar nesta temporada e rodada.
          </p>
        </div>
      </main>
    );
  }

  const runA =
    availableRuns.find((run) => run.driver_id === params.a) ?? availableRuns[0];

  const runB =
    availableRuns.find(
      (run) => run.driver_id === params.b && run.driver_id !== runA.driver_id
    ) ??
    availableRuns.find((run) => run.driver_id !== runA.driver_id) ??
    availableRuns[1];

  const reportA = await getStaticReportByPath(runA.path);
  const reportB = await getStaticReportByPath(runB.path);

  const driverA = getDriverName(reportA);
  const driverB = getDriverName(reportB);

  const metaA = getDriverMeta(runA.driver_id);
  const metaB = getDriverMeta(runB.driver_id);

  const displayNameA = metaA?.name ?? driverA;
  const displayNameB = metaB?.name ?? driverB;

  const scoreA = getScore(reportA);
  const scoreB = getScore(reportB);

  const p50A = getP50(reportA);
  const p50B = getP50(reportB);

  const p90A = getP90(reportA);
  const p90B = getP90(reportB);

  const riskA = getRiskSpread(reportA);
  const riskB = getRiskSpread(reportB);

  const deltaScore =
    scoreA !== undefined && scoreB !== undefined ? scoreB - scoreA : undefined;
  const deltaP50 =
    p50A !== undefined && p50B !== undefined ? p50B - p50A : undefined;
  const deltaP90 =
    p90A !== undefined && p90B !== undefined ? p90B - p90A : undefined;
  const deltaRisk =
    riskA !== undefined && riskB !== undefined ? riskB - riskA : undefined;

  const comparisonSummary = buildComparisonSummary({
    driverA: displayNameA,
    driverB: displayNameB,
    scoreA,
    scoreB,
    p50A,
    p50B,
    p90A,
    p90B,
    riskA,
    riskB,
  });

  const winnerByScore = getMetricWinnerName(
    displayNameA,
    displayNameB,
    scoreA,
    scoreB
  );
  const winnerByP50 = getMetricWinnerName(
    displayNameA,
    displayNameB,
    p50A,
    p50B
  );
  const winnerByRisk = getMetricWinnerName(
    displayNameA,
    displayNameB,
    riskA,
    riskB
  );
  const overallWinner = getOverallWinner({
    aName: displayNameA,
    bName: displayNameB,
    scoreA,
    scoreB,
    p50A,
    p50B,
    p90A,
    p90B,
    riskA,
    riskB,
  });

  const scoreBars = getBarWidths(scoreA, scoreB);
  const p50Bars = getBarWidths(p50A, p50B);
  const p90Bars = getBarWidths(p90A, p90B);
  const riskBars = getBarWidths(riskA, riskB);

  const rows = [
    {
      metric: "Driver",
      a: displayNameA,
      b: displayNameB,
    },
    {
      metric: "Team",
      a: metaA?.team ?? "N/A",
      b: metaB?.team ?? "N/A",
    },
    {
      metric: "Recommended",
      a: formatStrategyName(reportA.simulation.recommended_strategy),
      b: formatStrategyName(reportB.simulation.recommended_strategy),
    },
    {
      metric: "Best pit",
      a: getBestPit(reportA) ? `Lap ${getBestPit(reportA)}` : "N/A",
      b: getBestPit(reportB) ? `Lap ${getBestPit(reportB)}` : "N/A",
    },
    {
      metric: "Pit window",
      a: getPitWindow(reportA),
      b: getPitWindow(reportB),
    },
    {
      metric: "Tyre plan",
      a: getTyrePlanLabel(reportA),
      b: getTyrePlanLabel(reportB),
    },
    {
      metric: "Score",
      a: scoreA?.toFixed(2) ?? "N/A",
      b: scoreB?.toFixed(2) ?? "N/A",
      aRaw: scoreA,
      bRaw: scoreB,
    },
    {
      metric: "p50",
      a: formatSeconds(p50A),
      b: formatSeconds(p50B),
      aRaw: p50A,
      bRaw: p50B,
    },
    {
      metric: "p90",
      a: formatSeconds(p90A),
      b: formatSeconds(p90B),
      aRaw: p90A,
      bRaw: p90B,
    },
    {
      metric: "Risk spread",
      a: formatSeconds(riskA),
      b: formatSeconds(riskB),
      aRaw: riskA,
      bRaw: riskB,
    },
  ];

  return (
    <main className="px-6 pb-20 pt-10 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-4xl">
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Head to head
              </p>

              <h1 className="mt-4 text-4xl font-semibold tracking-tight sm:text-6xl">
                Compare runs,
                <span className="block text-zinc-500">driver vs driver.</span>
              </h1>

              <p className="mt-5 max-w-3xl text-base leading-7 text-zinc-300 sm:text-lg">
                Compare dois pilotos da mesma rodada usando as runs exportadas do
                ARES.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-4 lg:min-w-[340px]">
              <div className="flex items-center gap-4">
                {raceDisplay.flagImage ? (
                  <div className="flex h-14 w-14 items-center justify-center rounded-full border border-white/10 bg-white/[0.03]">
                    <div className="relative h-10 w-10 overflow-hidden rounded-full">
                      <Image
                        src={raceDisplay.flagImage}
                        alt={raceDisplay.title}
                        fill
                        sizes="40px"
                        className="object-cover"
                      />
                    </div>
                  </div>
                ) : null}

                <div className="min-w-0">
                  <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                    Race selected
                  </p>
                  <p className="mt-1 truncate text-lg font-semibold text-white">
                    {raceDisplay.title}
                  </p>
                  <p className="mt-1 text-sm text-zinc-400">
                    Season {selectedSeason}
                    {raceDisplay.date ? ` · ${raceDisplay.date}` : ""}
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-8 flex flex-wrap gap-3">
            {seasons.map((season) => (
              <Link
                key={season}
                href={`/compare?season=${season}`}
                className={`rounded-full border px-4 py-2 text-sm transition ${
                  season === selectedSeason
                    ? "border-orange-400 bg-orange-500/10 text-orange-100"
                    : "border-white/10 text-zinc-300 hover:bg-white/5"
                }`}
              >
                {season}
              </Link>
            ))}
          </div>

          <div className="mt-4 flex flex-wrap gap-3">
            {rounds.map((round) => {
              const roundDisplay = getRoundDisplay(selectedSeason, round);

              return (
                <Link
                  key={round}
                  href={`/compare?season=${selectedSeason}&round=${round}`}
                  className={`rounded-full border px-4 py-2 text-sm transition ${
                    round === selectedRound
                      ? "border-orange-400 bg-orange-500/10 text-orange-100"
                      : "border-white/10 text-zinc-300 hover:bg-white/5"
                  }`}
                >
                  {roundDisplay.title}
                </Link>
              );
            })}
          </div>
        </section>

        <section className="mt-8 grid gap-6 lg:grid-cols-2">
          <div className="space-y-4">
            <CompareDriverCard
              driverId={runA.driver_id}
              title="Driver A"
              strategy={formatStrategyName(reportA.simulation.recommended_strategy)}
              bestPit={getBestPit(reportA) ? `Lap ${getBestPit(reportA)}` : "N/A"}
              tyrePlan={getTyrePlanLabel(reportA)}
              score={scoreA?.toFixed(2) ?? "N/A"}
            />

            <CompareDriverSelect
              label="Select driver A"
              value={runA.driver_id}
              options={availableRuns.map((run) => ({
                value: run.driver_id,
                label: getDriverMeta(run.driver_id)?.name ?? run.driver_id,
              }))}
              season={selectedSeason}
              round={selectedRound}
              fixedDriverId={runB.driver_id}
              target="a"
            />
          </div>

          <div className="space-y-4">
            <CompareDriverCard
              driverId={runB.driver_id}
              title="Driver B"
              strategy={formatStrategyName(reportB.simulation.recommended_strategy)}
              bestPit={getBestPit(reportB) ? `Lap ${getBestPit(reportB)}` : "N/A"}
              tyrePlan={getTyrePlanLabel(reportB)}
              score={scoreB?.toFixed(2) ?? "N/A"}
            />

            <CompareDriverSelect
              label="Select driver B"
              value={runB.driver_id}
              options={availableRuns
                .filter((run) => run.driver_id !== runA.driver_id)
                .map((run) => ({
                  value: run.driver_id,
                  label: getDriverMeta(run.driver_id)?.name ?? run.driver_id,
                }))}
              season={selectedSeason}
              round={selectedRound}
              fixedDriverId={runA.driver_id}
              target="b"
            />
          </div>
        </section>

        <section className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-[1.5rem] border border-yellow-500/20 bg-yellow-500/10 p-5">
            <div className="flex items-center gap-3">
              <Trophy size={18} className="text-yellow-300" />
              <p className="text-xs uppercase tracking-[0.2em] text-yellow-200">
                Overall winner
              </p>
            </div>
            <p className="mt-4 text-3xl font-semibold text-white">
              {overallWinner}
            </p>
            <p className="mt-3 text-sm text-yellow-100/80">
              Combined view across score, p50, p90 and risk.
            </p>
          </div>

          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <div className="flex items-center gap-3">
              <Swords size={18} className="text-orange-300" />
              <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                Best score
              </p>
            </div>
            <p className="mt-4 text-3xl font-semibold text-white">
              {winnerByScore}
            </p>
            <p className="mt-3 text-sm text-zinc-400">
              Lower score indicates the stronger simulated outcome.
            </p>
          </div>

          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <div className="flex items-center gap-3">
              <Gauge size={18} className="text-orange-300" />
              <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                Fastest p50
              </p>
            </div>
            <p className="mt-4 text-3xl font-semibold text-white">
              {winnerByP50}
            </p>
            <p className="mt-3 text-sm text-zinc-400">
              Lower p50 means a faster median race simulation.
            </p>
          </div>

          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <div className="flex items-center gap-3">
              <ShieldAlert size={18} className="text-orange-300" />
              <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                Lowest risk
              </p>
            </div>
            <p className="mt-4 text-3xl font-semibold text-white">
              {winnerByRisk}
            </p>
            <p className="mt-3 text-sm text-zinc-400">
              Lower risk spread indicates a more robust outcome.
            </p>
          </div>
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
          <div className="flex items-center gap-3">
            <Activity size={18} className="text-orange-300" />
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Visual comparison
              </p>
              <h2 className="mt-2 text-3xl font-semibold">Metric pulse</h2>
            </div>
          </div>

          <div className="mt-6 space-y-5">
            <div>
              <div className="mb-2 flex items-center justify-between text-sm text-zinc-400">
                <span>Score</span>
                <span>{displayNameA} vs {displayNameB}</span>
              </div>
              <div className="grid gap-2 md:grid-cols-2">
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: scoreBars.aWidth,
                      backgroundColor: metaA?.color ?? "#ffffff",
                    }}
                  />
                </div>
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: scoreBars.bWidth,
                      backgroundColor: metaB?.color ?? "#ffffff",
                    }}
                  />
                </div>
              </div>
            </div>

            <div>
              <div className="mb-2 flex items-center justify-between text-sm text-zinc-400">
                <span>p50</span>
                <span>{formatSeconds(p50A)} vs {formatSeconds(p50B)}</span>
              </div>
              <div className="grid gap-2 md:grid-cols-2">
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: p50Bars.aWidth,
                      backgroundColor: metaA?.color ?? "#ffffff",
                    }}
                  />
                </div>
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: p50Bars.bWidth,
                      backgroundColor: metaB?.color ?? "#ffffff",
                    }}
                  />
                </div>
              </div>
            </div>

            <div>
              <div className="mb-2 flex items-center justify-between text-sm text-zinc-400">
                <span>p90</span>
                <span>{formatSeconds(p90A)} vs {formatSeconds(p90B)}</span>
              </div>
              <div className="grid gap-2 md:grid-cols-2">
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: p90Bars.aWidth,
                      backgroundColor: metaA?.color ?? "#ffffff",
                    }}
                  />
                </div>
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: p90Bars.bWidth,
                      backgroundColor: metaB?.color ?? "#ffffff",
                    }}
                  />
                </div>
              </div>
            </div>

            <div>
              <div className="mb-2 flex items-center justify-between text-sm text-zinc-400">
                <span>Risk spread</span>
                <span>{formatSeconds(riskA)} vs {formatSeconds(riskB)}</span>
              </div>
              <div className="grid gap-2 md:grid-cols-2">
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: riskBars.aWidth,
                      backgroundColor: metaA?.color ?? "#ffffff",
                    }}
                  />
                </div>
                <div className="rounded-full bg-white/5 p-1">
                  <div
                    className="h-3 rounded-full"
                    style={{
                      width: riskBars.bWidth,
                      backgroundColor: metaB?.color ?? "#ffffff",
                    }}
                  />
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
              Δ Score (B - A)
            </p>
            <p className="mt-4 text-4xl font-semibold">{formatDelta(deltaScore)}</p>
            <p className="mt-3 text-sm text-zinc-400">Negative = B better</p>
          </div>

          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
              Δ p50 (B - A)
            </p>
            <p className="mt-4 text-4xl font-semibold">
              {deltaP50 !== undefined ? `${formatDelta(deltaP50)}s` : "N/A"}
            </p>
            <p className="mt-3 text-sm text-zinc-400">Negative = B faster</p>
          </div>

          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
              Δ p90 (B - A)
            </p>
            <p className="mt-4 text-4xl font-semibold">
              {deltaP90 !== undefined ? `${formatDelta(deltaP90)}s` : "N/A"}
            </p>
            <p className="mt-3 text-sm text-zinc-400">
              Negative = B more robust
            </p>
          </div>

          <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.03] p-5">
            <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
              Δ Risk (B - A)
            </p>
            <p className="mt-4 text-4xl font-semibold">
              {deltaRisk !== undefined ? `${formatDelta(deltaRisk)}s` : "N/A"}
            </p>
            <p className="mt-3 text-sm text-zinc-400">Negative = B less risk</p>
          </div>
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Replay
              </p>
              <h2 className="mt-3 text-3xl font-semibold">
                Take this duel to Battle
              </h2>
              <p className="mt-3 max-w-2xl text-zinc-400">
                Open a didactic replay using the currently selected season,
                round and drivers.
              </p>
            </div>

            <Link
              href={`/battle?season=${selectedSeason}&round=${selectedRound}&a=${runA.driver_id}&b=${runB.driver_id}`}
              className="inline-flex rounded-full bg-orange-500 px-6 py-3 text-sm font-medium text-black transition hover:bg-orange-400"
            >
              Open Battle
            </Link>
          </div>
        </section>

        <section className="mt-8 rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Detailed comparison
          </p>
          <h2 className="mt-3 text-3xl font-semibold">Side-by-side table</h2>

          <div className="mt-5 rounded-2xl border border-white/10 bg-black/20 p-5">
            <p className="text-sm leading-7 text-zinc-300">{comparisonSummary}</p>
          </div>

          <div className="mt-6 overflow-hidden rounded-[1.5rem] border border-white/10">
            <table className="w-full border-collapse text-left">
              <thead className="bg-white/[0.04]">
                <tr>
                  <th className="px-4 py-4 text-sm font-medium text-zinc-400">
                    Metric
                  </th>
                  <th className="px-4 py-4 text-sm font-medium text-zinc-400">
                    A
                  </th>
                  <th className="px-4 py-4 text-sm font-medium text-zinc-400">
                    B
                  </th>
                </tr>
              </thead>

              <tbody>
                {rows.map((row) => {
                  const winnerClass = getWinnerClass(
                    row.metric,
                    row.aRaw,
                    row.bRaw
                  );

                  return (
                    <tr key={row.metric} className="border-t border-white/10">
                      <td className="px-4 py-4 text-sm text-white">{row.metric}</td>

                      <td className="px-4 py-4 text-sm">
                        <div
                          className={`rounded-xl px-3 py-2 text-zinc-300 transition ${winnerClass.a}`}
                        >
                          {row.a}
                        </div>
                      </td>

                      <td className="px-4 py-4 text-sm">
                        <div
                          className={`rounded-xl px-3 py-2 text-zinc-300 transition ${winnerClass.b}`}
                        >
                          {row.b}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </main>
  );
}