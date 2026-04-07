import Image from "next/image";
import Link from "next/link";
import {
  Trophy,
  Gauge,
  Swords,
  ShieldAlert,
} from "lucide-react";
import { RaceReplayCanvas } from "@/components/dashboard/RaceReplayCanvas";
import { BattleDriverSelect } from "@/components/dashboard/BattleDriverSelect";
import { getDriverMeta } from "@/lib/drivers";
import { getTrackByRound } from "@/lib/tracks";
import { getRoundDisplay } from "@/lib/catalog";
import { buildRacePlanFromReport } from "@/lib/race-plan";
import {
  getAvailableRounds,
  getAvailableSeasons,
  getP50,
  getRiskSpread,
  getRunsIndex,
  getScore,
  getStaticReportByPath,
  getTyrePlanLabel,
  getUniqueDriversForRound,
  formatStrategyName,
} from "@/lib/report";

type BattlePageProps = {
  searchParams?: Promise<{
    season?: string;
    round?: string;
    a?: string;
    b?: string;
  }>;
};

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
  riskA,
  riskB,
}: {
  aName: string;
  bName: string;
  scoreA?: number;
  scoreB?: number;
  p50A?: number;
  p50B?: number;
  riskA?: number;
  riskB?: number;
}) {
  let aPoints = 0;
  let bPoints = 0;

  const metrics = [
    [scoreA, scoreB],
    [p50A, p50B],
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

export default async function BattlePage({ searchParams }: BattlePageProps) {
  const params = (await searchParams) ?? {};
  const index = await getRunsIndex();

  const seasons = getAvailableSeasons(index);
  const selectedSeason = params.season ?? seasons[seasons.length - 1] ?? "2025";

  const rounds = getAvailableRounds(index, selectedSeason);
  const selectedRound = params.round ?? rounds[0] ?? "1";

  const track = getTrackByRound(selectedRound, "real");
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
            There are not enough drivers available for a battle in this season and round.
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

  const metaA = getDriverMeta(runA.driver_id);
  const metaB = getDriverMeta(runB.driver_id);

  const displayNameA = metaA?.name ?? runA.driver_id;
  const displayNameB = metaB?.name ?? runB.driver_id;

  const planA = buildRacePlanFromReport(reportA, metaA, 58);
  const planB = buildRacePlanFromReport(reportB, metaB, 58);

  const scoreA = planA.score ?? getScore(reportA);
  const scoreB = planB.score ?? getScore(reportB);
  const p50A = planA.p50 ?? getP50(reportA);
  const p50B = planB.p50 ?? getP50(reportB);
  const riskA = planA.risk ?? getRiskSpread(reportA);
  const riskB = planB.risk ?? getRiskSpread(reportB);

  const overallWinner = getOverallWinner({
    aName: displayNameA,
    bName: displayNameB,
    scoreA,
    scoreB,
    p50A,
    p50B,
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

  return (
    <main className="px-6 pb-20 pt-10 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-4xl">
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Battle mode
              </p>

              <h1 className="mt-4 text-4xl font-semibold tracking-tight sm:text-6xl">
                Strategy replay,
                <span className="block text-zinc-500">driver vs driver.</span>
              </h1>

              <p className="mt-5 max-w-3xl text-base leading-7 text-zinc-300 sm:text-lg">
                A didactic replay driven by exported ARES runs for the selected round.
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
                href={`/battle?season=${season}`}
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
                  href={`/battle?season=${selectedSeason}&round=${round}`}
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
          <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
            <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
              Driver A
            </p>

            <div className="mt-4 flex items-start justify-between gap-4">
              <div className="min-w-0">
                <h2 className="truncate text-3xl font-semibold text-white">
                  {displayNameA}
                </h2>
                <p className="mt-2 text-zinc-400">{metaA?.team ?? "Unknown team"}</p>
              </div>

              <div
                className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl text-base font-semibold text-black"
                style={{ backgroundColor: metaA?.color ?? "#ffffff" }}
              >
                {metaA?.initials ?? runA.driver_id.slice(0, 2).toUpperCase()}
              </div>
            </div>

            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
                  Strategy
                </p>
                <p className="mt-2 text-sm font-medium text-white">
                  {formatStrategyName(planA.recommendedStrategy ?? reportA.simulation.recommended_strategy)}
                </p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
                  Tyre plan
                </p>
                <p className="mt-2 text-sm font-medium text-white">
                  {getTyrePlanLabel(reportA)}
                </p>
              </div>
            </div>

            <div className="mt-6">
              <BattleDriverSelect
                label="Select driver A"
                value={runA.driver_id}
                season={selectedSeason}
                round={selectedRound}
                otherDriver={runB.driver_id}
                mode="a"
                options={availableRuns.map((run) => {
                  const meta = getDriverMeta(run.driver_id);
                  return {
                    driver_id: run.driver_id,
                    label: meta?.name ?? run.driver_id,
                  };
                })}
              />
            </div>
          </div>

          <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
            <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
              Driver B
            </p>

            <div className="mt-4 flex items-start justify-between gap-4">
              <div className="min-w-0">
                <h2 className="truncate text-3xl font-semibold text-white">
                  {displayNameB}
                </h2>
                <p className="mt-2 text-zinc-400">{metaB?.team ?? "Unknown team"}</p>
              </div>

              <div
                className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl text-base font-semibold text-black"
                style={{ backgroundColor: metaB?.color ?? "#ffffff" }}
              >
                {metaB?.initials ?? runB.driver_id.slice(0, 2).toUpperCase()}
              </div>
            </div>

            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
                  Strategy
                </p>
                <p className="mt-2 text-sm font-medium text-white">
                  {formatStrategyName(planB.recommendedStrategy ?? reportB.simulation.recommended_strategy)}
                </p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
                  Tyre plan
                </p>
                <p className="mt-2 text-sm font-medium text-white">
                  {getTyrePlanLabel(reportB)}
                </p>
              </div>
            </div>

            <div className="mt-6">
              <BattleDriverSelect
                label="Select driver B"
                value={runB.driver_id}
                season={selectedSeason}
                round={selectedRound}
                otherDriver={runA.driver_id}
                mode="b"
                options={availableRuns.map((run) => {
                  const meta = getDriverMeta(run.driver_id);
                  return {
                    driver_id: run.driver_id,
                    label: meta?.name ?? run.driver_id,
                  };
                })}
              />
            </div>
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
              Combined view across score, p50 and risk.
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
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
                Replay mode
              </p>
              <h2 className="mt-3 text-3xl font-semibold">
                Premium battle visualizer
              </h2>
              <p className="mt-3 max-w-2xl text-zinc-400">
                A stylized replay environment focused on duel readability, pacing and pit
                timing, based on exported ARES runs.
              </p>
            </div>

            <Link
              href={`/compare?season=${selectedSeason}&round=${selectedRound}&a=${runA.driver_id}&b=${runB.driver_id}`}
              className="inline-flex rounded-full border border-white/10 px-6 py-3 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.05]"
            >
              Open Compare
            </Link>
          </div>
        </section>

        <section className="mt-8">
          <RaceReplayCanvas
            driverA={metaA?.initials ?? runA.driver_id.toUpperCase()}
            driverB={metaB?.initials ?? runB.driver_id.toUpperCase()}
            colorA={metaA?.color ?? "#ff8000"}
            colorB={metaB?.color ?? "#ffffff"}
            scoreA={scoreA}
            scoreB={scoreB}
            p50A={p50A}
            p50B={p50B}
            bestPitA={planA.pitLaps[0]}
            bestPitB={planB.pitLaps[0]}
            track={track}
            planA={planA}
            planB={planB}
          />
        </section>
      </div>
    </main>
  );
}