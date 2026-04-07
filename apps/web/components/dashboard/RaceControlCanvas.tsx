"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Pause, Play, RotateCcw } from "lucide-react";
import { TrackDefinition, TrackPoint } from "@/lib/tracks";

type Compound = "HARD" | "MEDIUM" | "SOFT";
type DriverMode = "NEUTRAL" | "ATTACK" | "DEFEND" | "SAVE" | "PUSH";
type RunningStatus = "READY" | "GREEN" | "SAFETY CAR" | "VSC";
type DisplayStatus = RunningStatus | "PAUSED";

type Starter = {
  driverId: string;
  label: string;
  color: string;
  team: string;
  compound: Compound;
  pace: number;
  pitLap: number;
};

type RaceControlCanvasProps = {
  track: TrackDefinition;
  starters: Starter[];
};

type CanvasPoint = {
  x: number;
  y: number;
};

type DriverState = Starter & {
  lap: number;
  progress: number;
  wear: number;
  currentCompound: Compound;
  hasPitted: boolean;
  pitFrames: number;
  lastPitLap?: number;
  totalDistance: number;
  mode: DriverMode;
  gapToLeader: number;
  gapToFront: number | null;
  overtakeLockUntil: number;
};

type EventItem = {
  id: string;
  text: string;
};

type SimulationState = {
  drivers: DriverState[];
  frame: number;
  lap: number;
  raceStatus: RunningStatus;
  neutralizationType: "SC" | "VSC" | null;
  neutralizationFrames: number;
  hasTriggeredNeutralization: boolean;
  scProgress: number;
};

function clamp(value: number, min: number, max: number) {
  return Math.max(min, Math.min(max, value));
}

function getTyreColor(compound: Compound) {
  if (compound === "SOFT") return "#ff4d4f";
  if (compound === "MEDIUM") return "#facc15";
  return "#f5f5f5";
}

function getCompoundWearRate(compound: Compound) {
  if (compound === "SOFT") return 1.55;
  if (compound === "MEDIUM") return 1.08;
  return 0.72;
}

function getBaseCompoundSpeed(compound: Compound) {
  if (compound === "SOFT") return 1.018;
  if (compound === "MEDIUM") return 1.0;
  return 0.978;
}

function getWearPenaltyMultiplier(compound: Compound, wear: number) {
  const w = clamp(wear, 0.08, 1);

  if (compound === "SOFT") {
    return 1 - Math.pow(w, 1.35) * 0.17;
  }

  if (compound === "MEDIUM") {
    return 1 - Math.pow(w, 1.2) * 0.12;
  }

  return 1 - Math.pow(w, 1.05) * 0.07;
}

function getHardWarmupMultiplier(compound: Compound, wear: number) {
  if (compound !== "HARD") return 1;

  const normalized = clamp((wear - 0.08) / 0.22, 0, 1);
  return 0.955 + normalized * 0.045;
}

function formatGap(seconds: number | null) {
  if (seconds === null) return "—";
  if (seconds < 1) return `+${seconds.toFixed(3)}s`;
  return `+${seconds.toFixed(2)}s`;
}

function getBounds(points: TrackPoint[]) {
  let minX = Infinity;
  let maxX = -Infinity;
  let minY = Infinity;
  let maxY = -Infinity;

  for (const p of points) {
    minX = Math.min(minX, p.x);
    maxX = Math.max(maxX, p.x);
    minY = Math.min(minY, p.y);
    maxY = Math.max(maxY, p.y);
  }

  return { minX, maxX, minY, maxY };
}

function createProjector(points: TrackPoint[], width: number, height: number) {
  const bounds = getBounds(points);

  const padX = width * 0.12;
  const padY = height * 0.16;

  const trackWidth = Math.max(bounds.maxX - bounds.minX, 0.001);
  const trackHeight = Math.max(bounds.maxY - bounds.minY, 0.001);

  const usableWidth = width - padX * 2;
  const usableHeight = height - padY * 2;

  const scale = Math.min(usableWidth / trackWidth, usableHeight / trackHeight);

  const offsetX = (width - trackWidth * scale) / 2 - bounds.minX * scale;
  const offsetY = (height - trackHeight * scale) / 2 - bounds.minY * scale;

  return function project(point: TrackPoint): CanvasPoint {
    return {
      x: point.x * scale + offsetX,
      y: point.y * scale + offsetY,
    };
  };
}

function getClosedSplinePoint(points: TrackPoint[], t: number): TrackPoint {
  const count = points.length;
  if (count === 0) return { x: 0.5, y: 0.5 };
  if (count === 1) return points[0];

  const wrapped = ((t % 1) + 1) % 1;
  const scaled = wrapped * count;
  const i1 = Math.floor(scaled) % count;
  const localT = scaled - i1;

  const i0 = (i1 - 1 + count) % count;
  const i2 = (i1 + 1) % count;
  const i3 = (i1 + 2) % count;

  const p0 = points[i0];
  const p1 = points[i1];
  const p2 = points[i2];
  const p3 = points[i3];

  const tt = localT;
  const tt2 = tt * tt;
  const tt3 = tt2 * tt;

  return {
    x:
      0.5 *
      ((2 * p1.x) +
        (-p0.x + p2.x) * tt +
        (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * tt2 +
        (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * tt3),
    y:
      0.5 *
      ((2 * p1.y) +
        (-p0.y + p2.y) * tt +
        (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * tt2 +
        (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * tt3),
  };
}

function getPathPoint(
  points: TrackPoint[],
  t: number,
  projector: (point: TrackPoint) => CanvasPoint
) {
  return projector(getClosedSplinePoint(points, t));
}

function drawSmoothClosedPath(
  context: CanvasRenderingContext2D,
  points: TrackPoint[],
  projector: (point: TrackPoint) => CanvasPoint,
  samples = 260
) {
  if (points.length === 0) return;

  const first = projector(getClosedSplinePoint(points, 0));
  context.beginPath();
  context.moveTo(first.x, first.y);

  for (let i = 1; i <= samples; i += 1) {
    const p = projector(getClosedSplinePoint(points, i / samples));
    context.lineTo(p.x, p.y);
  }

  context.closePath();
}

function drawTrack(
  context: CanvasRenderingContext2D,
  points: TrackPoint[],
  projector: (point: TrackPoint) => CanvasPoint
) {
  drawSmoothClosedPath(context, points, projector);
  context.lineCap = "round";
  context.lineJoin = "round";
  context.lineWidth = 20;
  context.strokeStyle = "rgba(255,255,255,0.16)";
  context.stroke();

  drawSmoothClosedPath(context, points, projector);
  context.lineWidth = 11;
  context.strokeStyle = "rgba(32,35,45,1)";
  context.stroke();

  drawSmoothClosedPath(context, points, projector);
  context.lineWidth = 1.2;
  context.strokeStyle = "rgba(255,255,255,0.22)";
  context.stroke();
}

function drawLabel(
  context: CanvasRenderingContext2D,
  point: CanvasPoint,
  label: string
) {
  context.save();
  context.font = "700 11px Inter, Arial, sans-serif";

  const textWidth = context.measureText(label).width;
  const x = point.x + 12;
  const y = point.y - 18;
  const padX = 7;

  context.fillStyle = "rgba(10,12,18,0.92)";
  context.beginPath();
  context.roundRect(x, y, textWidth + padX * 2, 20, 7);
  context.fill();

  context.fillStyle = "rgba(255,255,255,0.96)";
  context.fillText(label, x + padX, y + 13.5);
  context.restore();
}

function drawCarDot(
  context: CanvasRenderingContext2D,
  point: CanvasPoint,
  color: string,
  label: string,
  mode: DriverMode
) {
  context.save();

  const outerRadius =
    mode === "ATTACK" ? 15 : mode === "DEFEND" ? 14 : mode === "PUSH" ? 14 : 13;

  const glowColor =
    mode === "ATTACK"
      ? "rgba(255,128,0,0.30)"
      : mode === "DEFEND"
      ? "rgba(59,130,246,0.25)"
      : mode === "PUSH"
      ? "rgba(239,68,68,0.25)"
      : "rgba(255,255,255,0.10)";

  context.beginPath();
  context.fillStyle = glowColor;
  context.arc(point.x, point.y, outerRadius, 0, Math.PI * 2);
  context.fill();

  context.beginPath();
  context.fillStyle = color;
  context.arc(point.x, point.y, 9.5, 0, Math.PI * 2);
  context.fill();

  context.beginPath();
  context.lineWidth = 2;
  context.strokeStyle = "rgba(255,255,255,0.24)";
  context.arc(point.x, point.y, 9.5, 0, Math.PI * 2);
  context.stroke();

  context.restore();

  drawLabel(context, point, label);
}

function drawSafetyCar(
  context: CanvasRenderingContext2D,
  point: CanvasPoint
) {
  context.save();

  context.beginPath();
  context.fillStyle = "rgba(255,255,255,0.18)";
  context.arc(point.x, point.y, 16, 0, Math.PI * 2);
  context.fill();

  context.beginPath();
  context.fillStyle = "#facc15";
  context.arc(point.x, point.y, 12, 0, Math.PI * 2);
  context.fill();

  context.beginPath();
  context.lineWidth = 2;
  context.strokeStyle = "rgba(255,255,255,0.3)";
  context.arc(point.x, point.y, 12, 0, Math.PI * 2);
  context.stroke();

  drawLabel(context, point, "SC");
  context.restore();
}

function createInitialDrivers(starters: Starter[]): DriverState[] {
  return starters.map((starter, index) => ({
    ...starter,
    lap: 1,
    progress: 0.02 - index * 0.018,
    wear: 0.08,
    currentCompound: starter.compound,
    hasPitted: false,
    pitFrames: 0,
    totalDistance: 1,
    mode: "NEUTRAL",
    gapToLeader: 0,
    gapToFront: index === 0 ? null : 0,
    overtakeLockUntil: 0,
  }));
}

function createInitialSimulation(starters: Starter[]): SimulationState {
  return {
    drivers: createInitialDrivers(starters),
    frame: 0,
    lap: 1,
    raceStatus: "READY",
    neutralizationType: null,
    neutralizationFrames: 0,
    hasTriggeredNeutralization: false,
    scProgress: 0.08,
  };
}

export function RaceControlCanvas({
  track,
  starters,
}: RaceControlCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const animationRef = useRef<number | null>(null);
  const simulationRef = useRef<SimulationState>(createInitialSimulation(starters));

  const [leaderboard, setLeaderboard] = useState<DriverState[]>(
    [...simulationRef.current.drivers].sort((a, b) => b.totalDistance - a.totalDistance)
  );
  const [events, setEvents] = useState<EventItem[]>([
    { id: "boot", text: "Race control ready." },
  ]);
  const [isRunning, setIsRunning] = useState(false);
  const [displayLap, setDisplayLap] = useState(1);
  const [displayStatus, setDisplayStatus] = useState<DisplayStatus>("READY");

  const startersKey = useMemo(() => JSON.stringify(starters), [starters]);

  useEffect(() => {
    const initial = createInitialSimulation(starters);
    simulationRef.current = initial;
    setLeaderboard(
      [...initial.drivers].sort((a, b) => b.totalDistance - a.totalDistance)
    );
    setDisplayLap(1);
    setDisplayStatus("READY");
    setEvents([{ id: "boot", text: "Race control ready." }]);
    setIsRunning(false);
  }, [startersKey]);

  useEffect(() => {
    const canvasEl = canvasRef.current;
    if (!canvasEl) return;

    const ctx = canvasEl.getContext("2d");
    if (!ctx) return;

    const dpr = window.devicePixelRatio || 1;
    let width = canvasEl.clientWidth;
    let height = canvasEl.clientHeight;

    const setupCanvas = () => {
      width = canvasEl.clientWidth;
      height = canvasEl.clientHeight;

      canvasEl.width = width * dpr;
      canvasEl.height = height * dpr;

      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.scale(dpr, dpr);
    };

    const pushEvent = (text: string) => {
      setEvents((prev) => {
        const next = [{ id: `${Date.now()}-${Math.random()}`, text }, ...prev];
        return next.slice(0, 10);
      });
    };

    const tickSimulation = () => {
      const sim = simulationRef.current;
      sim.frame += 1;

      if (!sim.hasTriggeredNeutralization && sim.frame > 1800) {
        sim.hasTriggeredNeutralization = true;
        sim.neutralizationType = Math.random() > 0.55 ? "SC" : "VSC";
        sim.neutralizationFrames = sim.neutralizationType === "SC" ? 420 : 280;

        if (sim.neutralizationType === "SC") {
          sim.raceStatus = "SAFETY CAR";
          pushEvent("Safety Car deployed.");
        } else {
          sim.raceStatus = "VSC";
          pushEvent("Virtual Safety Car deployed.");
        }
      }

      if (sim.neutralizationFrames > 0) {
        sim.neutralizationFrames -= 1;

        if (sim.neutralizationType === "SC") {
          const leaderProgress =
            [...sim.drivers].sort((a, b) => b.totalDistance - a.totalDistance)[0]
              ?.progress ?? 0.02;

          const targetSc = (leaderProgress + 0.04) % 1;
          const delta = (targetSc - sim.scProgress + 1) % 1;
          sim.scProgress += Math.min(delta, 0.0012);

          if (sim.scProgress > 1) sim.scProgress -= 1;
        }

        if (sim.neutralizationFrames === 0) {
          if (sim.neutralizationType === "SC") {
            pushEvent("Safety Car in this lap.");
          } else if (sim.neutralizationType === "VSC") {
            pushEvent("VSC ending. Green flag conditions resumed.");
          }

          sim.neutralizationType = null;
          sim.raceStatus = "GREEN";
        }
      }

      const previousOrder = [...sim.drivers].sort(
        (a, b) => b.totalDistance - a.totalDistance
      );
      const previousIndexMap = new Map(
        previousOrder.map((driver, index) => [driver.driverId, index])
      );

      sim.drivers = sim.drivers.map((driver) => {
        let progress = driver.progress;
        let currentLap = driver.lap;
        let wear = driver.wear;
        let pitFrames = driver.pitFrames;
        let hasPitted = driver.hasPitted;
        let currentCompound = driver.currentCompound;
        let lastPitLap = driver.lastPitLap;
        let mode: DriverMode = "NEUTRAL";
        let overtakeLockUntil = driver.overtakeLockUntil;

        const currentIndex = previousOrder.findIndex((d) => d.driverId === driver.driverId);
        const front = currentIndex > 0 ? previousOrder[currentIndex - 1] : null;
        const behind =
          currentIndex < previousOrder.length - 1 ? previousOrder[currentIndex + 1] : null;

        const gapToFrontDistance = front
          ? Math.max(front.totalDistance - driver.totalDistance, 0)
          : null;
        const gapToBehindDistance = behind
          ? Math.max(driver.totalDistance - behind.totalDistance, 0)
          : null;

        if (!hasPitted && currentLap >= driver.pitLap) {
          pitFrames = 110;
          hasPitted = true;
          lastPitLap = currentLap;

          if (driver.currentCompound === "SOFT") {
            currentCompound = "MEDIUM";
          } else if (driver.currentCompound === "MEDIUM") {
            currentCompound = "HARD";
          } else {
            currentCompound = "HARD";
          }

          wear = 0.08;
          pushEvent(`${driver.label} pits for ${currentCompound}.`);
        }

        const compoundWearRate = getCompoundWearRate(currentCompound);
        const baseCompoundSpeed = getBaseCompoundSpeed(currentCompound);
        const wearPenalty = getWearPenaltyMultiplier(currentCompound, wear);
        const hardWarmup = getHardWarmupMultiplier(currentCompound, wear);

        let speedMultiplier = 1;
        let wearMultiplier = 1;
        let overtakeBoost = 1;
        let defendResistance = 1;

        if (sim.neutralizationType === "SC") {
          speedMultiplier = 0.42;
          wearMultiplier = 0.45;

          const gapToSc = (sim.scProgress - progress + 1) % 1;
          if (gapToSc < 0.02) {
            speedMultiplier *= 0.35;
          } else if (gapToSc < 0.05) {
            speedMultiplier *= 0.55;
          }
        } else if (sim.neutralizationType === "VSC") {
          speedMultiplier = 0.62;
          wearMultiplier = 0.65;
        } else {
          const canAttack =
            gapToFrontDistance !== null &&
            gapToFrontDistance < 0.018 &&
            wear < 0.78 &&
            pitFrames === 0;

          const shouldDefend =
            gapToBehindDistance !== null &&
            gapToBehindDistance < 0.016 &&
            pitFrames === 0;

          const shouldSave = wear > 0.84 && pitFrames === 0;
          const canPush =
            wear < 0.45 &&
            pitFrames === 0 &&
            gapToFrontDistance !== null &&
            gapToFrontDistance < 0.035;

          if (shouldSave) {
            mode = "SAVE";
            speedMultiplier *= 0.985;
            wearMultiplier *= 0.82;
          } else if (canAttack) {
            mode = "ATTACK";
            speedMultiplier *= 1.022;
            wearMultiplier *= 1.18;
            overtakeBoost = 1.02;
          } else if (shouldDefend) {
            mode = "DEFEND";
            speedMultiplier *= 1.004;
            wearMultiplier *= 1.10;
            defendResistance = 0.985;
          } else if (canPush) {
            mode = "PUSH";
            speedMultiplier *= 1.012;
            wearMultiplier *= 1.12;
          }
        }

        let baseSpeed =
          0.00172 *
          driver.pace *
          baseCompoundSpeed *
          wearPenalty *
          hardWarmup *
          speedMultiplier;

        if (
          front &&
          gapToFrontDistance !== null &&
          gapToFrontDistance < 0.012 &&
          gapToFrontDistance > 0.0022 &&
          sim.neutralizationType === null
        ) {
          const frontWearPenalty =
            front.wear > wear ? 1 + (front.wear - wear) * 0.02 : 1;

          const compoundAttackBonus =
            currentCompound === "SOFT"
              ? 1.012
              : currentCompound === "MEDIUM"
              ? 1.006
              : 1.0;

          baseSpeed *=
            overtakeBoost *
            frontWearPenalty *
            compoundAttackBonus *
            defendResistance;
        }

        if (pitFrames > 0) {
          pitFrames -= 1;
          progress += 0.00035;
          mode = "NEUTRAL";
        } else {
          progress += baseSpeed;

          const wearStep = 0.00028 * compoundWearRate * wearMultiplier;
          wear = clamp(wear + wearStep, 0.08, 1);
        }

        if (progress > 1) {
          progress -= 1;
          currentLap += 1;
        }

        return {
          ...driver,
          lap: currentLap,
          progress,
          wear,
          pitFrames,
          hasPitted,
          currentCompound,
          lastPitLap,
          totalDistance: currentLap + progress,
          mode,
          gapToLeader: 0,
          gapToFront: null,
          overtakeLockUntil,
        };
      });

      const confirmGap = 0.0032;
      const holdGap = 0.0048;
      const cooldownFrames = 90;

      const sorted = [...sim.drivers].sort((a, b) => {
        const diff = b.totalDistance - a.totalDistance;
        const aPrev = previousIndexMap.get(a.driverId) ?? 999;
        const bPrev = previousIndexMap.get(b.driverId) ?? 999;

        const aLocked = a.overtakeLockUntil > sim.frame;
        const bLocked = b.overtakeLockUntil > sim.frame;
        const veryClose = Math.abs(diff) < holdGap;

        if (veryClose || aLocked || bLocked) {
          return aPrev - bPrev;
        }

        return diff;
      });

      for (let i = 0; i < sorted.length - 1; i += 1) {
        const ahead = sorted[i];
        const behind = sorted[i + 1];

        const aheadPrev = previousIndexMap.get(ahead.driverId) ?? 999;
        const behindPrev = previousIndexMap.get(behind.driverId) ?? 999;

        const aheadWasBehindBefore = aheadPrev > behindPrev;
        const cleanGap = ahead.totalDistance - behind.totalDistance;

        if (aheadWasBehindBefore && cleanGap > confirmGap) {
          sorted[i] = {
            ...ahead,
            overtakeLockUntil: sim.frame + cooldownFrames,
          };
          sorted[i + 1] = {
            ...behind,
            overtakeLockUntil: sim.frame + cooldownFrames,
          };

          pushEvent(`${ahead.label} completed an overtake on ${behind.label}.`);
        }
      }

      const lapDistanceSeconds = 88;
      const leaderDistance = sorted[0]?.totalDistance ?? 0;

      sim.drivers = sorted.map((driver, index) => {
        const front = index > 0 ? sorted[index - 1] : null;
        const gapToLeaderLaps = Math.max(leaderDistance - driver.totalDistance, 0);
        const gapToFrontLaps = front
          ? Math.max(front.totalDistance - driver.totalDistance, 0)
          : null;

        return {
          ...driver,
          gapToLeader: gapToLeaderLaps * lapDistanceSeconds,
          gapToFront:
            gapToFrontLaps === null ? null : gapToFrontLaps * lapDistanceSeconds,
        };
      });

      sim.lap = sim.drivers[0]?.lap ?? 1;

      if (sim.raceStatus === "READY") {
        sim.raceStatus = "GREEN";
      }

      setLeaderboard(sim.drivers);
      setDisplayLap(sim.lap);
      setDisplayStatus(sim.raceStatus);
    };

    const drawFrame = () => {
      const projector = createProjector(track.layout, width, height);

      ctx.clearRect(0, 0, width, height);

      const bg = ctx.createLinearGradient(0, 0, 0, height);
      bg.addColorStop(0, "#0b0d14");
      bg.addColorStop(1, "#111524");
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, width, height);

      drawTrack(ctx, track.layout, projector);

      const sfT = 1.03;
      const p1 = getPathPoint(track.layout, sfT, projector);
      const p2 = getPathPoint(track.layout, sfT + 0.005, projector);

      const dx = p2.x - p1.x;
      const dy = p2.y - p1.y;
      const norm = Math.max(Math.hypot(dx, dy), 0.0001);
      const nx = -dy / norm;
      const ny = dx / norm;

      ctx.save();
      ctx.strokeStyle = "rgba(255,255,255,0.92)";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(p1.x - nx * 10, p1.y - ny * 10);
      ctx.lineTo(p1.x + nx * 10, p1.y + ny * 10);
      ctx.stroke();
      ctx.restore();

      const sim = simulationRef.current;

      sim.drivers.forEach((driver) => {
        const point = getPathPoint(track.layout, driver.progress, projector);
        drawCarDot(ctx, point, driver.color, driver.label, driver.mode);
      });

      if (sim.neutralizationType === "SC") {
        const scPoint = getPathPoint(track.layout, sim.scProgress, projector);
        drawSafetyCar(ctx, scPoint);
      }
    };

    setupCanvas();

    const loop = () => {
      if (isRunning) {
        tickSimulation();
      }
      drawFrame();
      animationRef.current = requestAnimationFrame(loop);
    };

    loop();

    const onResize = () => setupCanvas();
    window.addEventListener("resize", onResize);

    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
      window.removeEventListener("resize", onResize);
    };
  }, [isRunning, startersKey, track]);

  const handleStart = () => {
    const wasReady = simulationRef.current.raceStatus === "READY";
    setIsRunning(true);
    setDisplayStatus(wasReady ? "GREEN" : simulationRef.current.raceStatus);
    setEvents((prev) => [
      {
        id: `${Date.now()}-start`,
        text: wasReady ? "Green flag. Race started." : "Race resumed.",
      },
      ...prev,
    ]);
  };

  const handlePause = () => {
    setIsRunning(false);
    setDisplayStatus("PAUSED");
    setEvents((prev) => [
      { id: `${Date.now()}-pause`, text: "Race paused." },
      ...prev,
    ]);
  };

  const handleReset = () => {
    const initial = createInitialSimulation(starters);
    simulationRef.current = initial;
    setIsRunning(false);
    setLeaderboard(
      [...initial.drivers].sort((a, b) => b.totalDistance - a.totalDistance)
    );
    setDisplayLap(1);
    setDisplayStatus("READY");
    setEvents([{ id: "boot-reset", text: "Race control reset." }]);
  };

  const getModePill = (mode: DriverMode) => {
    if (mode === "ATTACK") {
      return "border-orange-500/20 bg-orange-500/10 text-orange-300";
    }
    if (mode === "DEFEND") {
      return "border-sky-500/20 bg-sky-500/10 text-sky-300";
    }
    if (mode === "SAVE") {
      return "border-yellow-500/20 bg-yellow-500/10 text-yellow-300";
    }
    if (mode === "PUSH") {
      return "border-red-500/20 bg-red-500/10 text-red-300";
    }
    return "border-white/10 bg-black/20 text-zinc-400";
  };

  return (
    <section className="grid gap-6 xl:grid-cols-[minmax(0,1.2fr)_390px]">
      <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
              Live race
            </p>
            <h2 className="mt-2 text-3xl font-semibold text-white">
              Multi-car replay
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleStart}
              className="inline-flex items-center gap-2 rounded-full border border-green-500/20 bg-green-500/10 px-4 py-2 text-sm text-green-300 transition hover:bg-green-500/15"
            >
              <Play size={16} />
              Start
            </button>

            <button
              onClick={handlePause}
              className="inline-flex items-center gap-2 rounded-full border border-yellow-500/20 bg-yellow-500/10 px-4 py-2 text-sm text-yellow-300 transition hover:bg-yellow-500/15"
            >
              <Pause size={16} />
              Pause
            </button>

            <button
              onClick={handleReset}
              className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-black/20 px-4 py-2 text-sm text-zinc-200 transition hover:bg-white/[0.05]"
            >
              <RotateCcw size={16} />
              Reset
            </button>

            <div className="rounded-full border border-white/10 bg-black/20 px-4 py-2 text-sm text-zinc-300">
              Lap {displayLap}
            </div>

            <div
              className={`rounded-full border px-4 py-2 text-sm ${
                displayStatus === "SAFETY CAR"
                  ? "border-yellow-500/20 bg-yellow-500/10 text-yellow-300"
                  : displayStatus === "VSC"
                  ? "border-orange-500/20 bg-orange-500/10 text-orange-300"
                  : displayStatus === "PAUSED"
                  ? "border-white/10 bg-black/20 text-zinc-300"
                  : displayStatus === "READY"
                  ? "border-blue-500/20 bg-blue-500/10 text-blue-300"
                  : "border-green-500/20 bg-green-500/10 text-green-300"
              }`}
            >
              {displayStatus}
            </div>
          </div>
        </div>

        <canvas
          ref={canvasRef}
          className="h-[560px] w-full rounded-[1.5rem] border border-white/10 bg-black/20"
        />
      </div>

      <div className="space-y-6">
        <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-5">
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Leaderboard
          </p>

          <div className="mt-5 space-y-3">
            {leaderboard.map((driver, index) => (
              <div
                key={driver.driverId}
                className="rounded-2xl border border-white/10 bg-black/20 p-4"
              >
                <div className="flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <div className="w-6 text-sm font-semibold text-zinc-400">
                      P{index + 1}
                    </div>
                    <div
                      className="h-3 w-3 rounded-full"
                      style={{ backgroundColor: driver.color }}
                    />
                    <div>
                      <p className="text-sm font-semibold text-white">
                        {driver.label}
                      </p>
                      <p className="text-xs text-zinc-500">{driver.team}</p>
                    </div>
                  </div>

                  <div className="text-right">
                    <p className="text-sm text-white">L{driver.lap}</p>
                    <p
                      className="text-xs font-medium"
                      style={{ color: getTyreColor(driver.currentCompound) }}
                    >
                      {driver.currentCompound}
                    </p>
                  </div>
                </div>

                <div className="mt-3 flex items-center justify-between gap-3">
                  <span
                    className={`rounded-full border px-2.5 py-1 text-[10px] font-medium ${getModePill(
                      driver.mode
                    )}`}
                  >
                    {driver.mode}
                  </span>

                  <div className="text-right text-[11px] text-zinc-500">
                    {index === 0 ? (
                      <span>Leader</span>
                    ) : (
                      <span>{formatGap(driver.gapToLeader)}</span>
                    )}
                  </div>
                </div>

                <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/10">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${Math.round(driver.wear * 100)}%`,
                      backgroundColor: getTyreColor(driver.currentCompound),
                    }}
                  />
                </div>

                <div className="mt-2 flex items-center justify-between text-xs text-zinc-500">
                  <span>Wear {Math.round(driver.wear * 100)}%</span>
                  <span>
                    {driver.gapToFront === null
                      ? "Leader"
                      : `Front ${formatGap(driver.gapToFront)}`}
                  </span>
                </div>

                <div className="mt-1 flex items-center justify-between text-xs text-zinc-500">
                  <span>
                    {driver.lastPitLap ? `Pit L${driver.lastPitLap}` : "No stop"}
                  </span>
                  <span>{driver.currentCompound}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-5">
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Event feed
          </p>

          <div className="mt-5 space-y-3">
            {events.map((event) => (
              <div
                key={event.id}
                className="rounded-2xl border border-white/10 bg-black/20 p-4 text-sm text-zinc-300"
              >
                {event.text}
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
