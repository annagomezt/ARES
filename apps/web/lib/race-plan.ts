export type Compound = "SOFT" | "MEDIUM" | "HARD";

export type RacePlanStint = {
  compound: Compound;
  startLap: number;
  endLap: number;
};

export type RacePlan = {
  driverId: string;
  label: string;
  team?: string;
  color?: string;
  score?: number;
  p50?: number;
  p90?: number;
  risk?: number;
  recommendedStrategy?: string;
  pitLaps: number[];
  stints: RacePlanStint[];
};

type FinalReportLike = {
  dataset?: {
    parameters?: {
      driver_id?: string | number;
    };
  };
  simulation?: {
    recommended_strategy?: string;
    top3?: Array<{
      score?: number;
      p50?: number;
      p90?: number;
    }>;
    pit_optimizer?: {
      best_pit_lap?: number;
      window?: {
        start?: number;
        end?: number;
      };
    };
    tyre_plan?: {
      start_compound?: string;
      stints?: Array<{
        compound?: string;
      }>;
      pit_reference?: {
        best_pit_lap?: number;
      };
    };
  };
};

function normalizeCompound(value?: string): Compound {
  const v = String(value ?? "").toUpperCase();

  if (v.includes("SOFT")) return "SOFT";
  if (v.includes("MEDIUM")) return "MEDIUM";
  return "HARD";
}

export function buildRacePlanFromReport(
  report: FinalReportLike | any,
  meta?: {
    name?: string;
    team?: string;
    color?: string;
    initials?: string;
  },
  totalLaps = 58
): RacePlan {
  const simulation = report?.simulation ?? {};
  const tyrePlan = simulation?.tyre_plan ?? {};
  const top = simulation?.top3?.[0];

  const driverId = String(
    report?.dataset?.parameters?.driver_id ?? "unknown"
  );

  const label = meta?.initials ?? driverId.slice(0, 3).toUpperCase();

  const pitFromOptimizer = simulation?.pit_optimizer?.best_pit_lap;
  const pitFromTyrePlan = tyrePlan?.pit_reference?.best_pit_lap;
  const primaryPitLap = pitFromTyrePlan ?? pitFromOptimizer;

  const rawStints = tyrePlan?.stints ?? [];
  const startCompound = normalizeCompound(tyrePlan?.start_compound);

  let stints: RacePlanStint[] = [];

  if (rawStints.length >= 2 && primaryPitLap) {
    const secondCompound = normalizeCompound(rawStints[1]?.compound);

    stints = [
      {
        compound: startCompound,
        startLap: 1,
        endLap: primaryPitLap,
      },
      {
        compound: secondCompound,
        startLap: primaryPitLap + 1,
        endLap: totalLaps,
      },
    ];
  } else {
    stints = [
      {
        compound: startCompound,
        startLap: 1,
        endLap: totalLaps,
      },
    ];
  }

  const p50 = top?.p50;
  const p90 = top?.p90;
  const risk =
    p50 !== undefined && p90 !== undefined ? p90 - p50 : undefined;

  return {
    driverId,
    label,
    team: meta?.team,
    color: meta?.color,
    score: top?.score,
    p50,
    p90,
    risk,
    recommendedStrategy: simulation?.recommended_strategy,
    pitLaps: primaryPitLap ? [primaryPitLap] : [],
    stints,
  };
}

export function getCurrentStint(
  plan: RacePlan,
  lapFloat: number
): RacePlanStint {
  const found = plan.stints.find(
    (stint) =>
      lapFloat >= stint.startLap && lapFloat <= stint.endLap + 0.999
  );

  return found ?? plan.stints[plan.stints.length - 1];
}

export function getWearFromRacePlan(
  plan: RacePlan,
  lap: number,
  progress: number
) {
  const lapFloat = lap + progress;
  const stint = getCurrentStint(plan, lapFloat);

  const stintSpan = Math.max(stint.endLap - stint.startLap + 1, 1);
  const doneInStint = clamp01((lapFloat - stint.startLap) / stintSpan);

  let shaped = doneInStint;

  if (stint.compound === "SOFT") {
    shaped = Math.pow(doneInStint, 0.82);
  } else if (stint.compound === "MEDIUM") {
    shaped = Math.pow(doneInStint, 0.95);
  } else {
    shaped = Math.pow(doneInStint, 1.12);
  }

  return {
    compound: stint.compound,
    wear: 0.08 + shaped * 0.92,
    stint,
  };
}

function clamp01(value: number) {
  return Math.max(0, Math.min(1, value));
}