import { promises as fs } from "fs";
import path from "path";
import { FinalReport } from "@/types/report";
import { RunsIndex, RunIndexItem } from "@/types/runs-index";

export function formatStrategyName(strategy?: string) {
  if (!strategy) return "N/A";
  return strategy.replaceAll("_", " ");
}

export function formatSeconds(value?: number) {
  if (value === undefined || value === null || Number.isNaN(value)) return "N/A";
  return `${value.toFixed(2)}s`;
}

export function getRiskSpread(report: FinalReport) {
  const top = report.simulation.top3?.[0];
  if (!top) return undefined;
  return top.p90 - top.p50;
}

export function getTyrePlanLabel(report: FinalReport) {
  const stints = report.simulation.tyre_plan?.stints ?? [];

  if (stints.length < 2) {
    return report.simulation.tyre_plan?.start_compound ?? "N/A";
  }

  const first = stints[0]?.compound ?? "N/A";
  const second = stints[1]?.compound ?? "N/A";
  return `${first} → ${second}`;
}

export function getTopResult(report: FinalReport) {
  return report.simulation.top3?.[0];
}

export function getScore(report: FinalReport) {
  return getTopResult(report)?.score;
}

export function getP50(report: FinalReport) {
  return getTopResult(report)?.p50;
}

export function getP90(report: FinalReport) {
  return getTopResult(report)?.p90;
}

export function getBestPit(report: FinalReport) {
  return report.simulation.pit_optimizer?.best_pit_lap;
}

export function getPitWindow(report: FinalReport) {
  const window = report.simulation.pit_optimizer?.window;
  if (!window) return "N/A";
  return `${window.start ?? "?"}–${window.end ?? "?"}`;
}

export function getDriverName(report: FinalReport) {
  return String(report.dataset.parameters?.driver_id ?? "N/A");
}

export function getRoundLabel(report: FinalReport) {
  const round = report.dataset.parameters?.round;
  return round ? `R${round}` : "N/A";
}

export async function getRunsIndex(): Promise<RunsIndex> {
  const filePath = path.join(process.cwd(), "public", "runs", "index.json");
  const fileContents = await fs.readFile(filePath, "utf-8");
  return JSON.parse(fileContents) as RunsIndex;
}

export async function getStaticReportByPath(runPath: string): Promise<FinalReport> {
  const cleanPath = runPath.replace(/^\/runs\//, "");

  const filePath = path.join(
    process.cwd(),
    "public",
    "runs",
    cleanPath,
    "final_report.json"
  );

  const fileContents = await fs.readFile(filePath, "utf-8");
  return JSON.parse(fileContents) as FinalReport;
}

export function getAvailableSeasons(index: RunsIndex) {
  return [...new Set(index.runs.map((run) => String(run.season)))].sort();
}

export function getAvailableRounds(index: RunsIndex, season: string) {
  return [
    ...new Set(
      index.runs
        .filter((run) => String(run.season) === season)
        .map((run) => String(run.round))
    ),
  ].sort((a, b) => Number(a) - Number(b));
}

export function getAvailableDrivers(
  index: RunsIndex,
  season: string,
  round: string
): RunIndexItem[] {
  return index.runs.filter(
    (run) => String(run.season) === season && String(run.round) === round
  );
}

export function getUniqueDriversForRound(
  index: RunsIndex,
  season: string,
  round: string
): RunIndexItem[] {
  const filtered = index.runs.filter(
    (run) => String(run.season) === season && String(run.round) === round
  );

  const uniqueMap = new Map<string, RunIndexItem>();

  for (const run of filtered) {
    if (!uniqueMap.has(run.driver_id)) {
      uniqueMap.set(run.driver_id, run);
    }
  }

  return Array.from(uniqueMap.values()).sort((a, b) =>
    a.driver_id.localeCompare(b.driver_id)
  );
}