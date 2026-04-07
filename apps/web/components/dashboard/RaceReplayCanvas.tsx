"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { TrackDefinition, TrackPoint } from "@/lib/tracks";
import { getWearFromRacePlan, type RacePlan } from "@/lib/race-plan";

type RaceReplayCanvasProps = {
  driverA: string;
  driverB: string;
  colorA: string;
  colorB: string;
  scoreA?: number;
  scoreB?: number;
  p50A?: number;
  p50B?: number;
  bestPitA?: number;
  bestPitB?: number;
  track: TrackDefinition;
  planA: RacePlan;
  planB: RacePlan;
};

type CanvasPoint = {
  x: number;
  y: number;
};

type TyreState = {
  compound: "HARD" | "MEDIUM" | "SOFT";
  wear: number;
};

function clamp(value: number, min: number, max: number) {
  return Math.max(min, Math.min(max, value));
}

function getTyreColor(compound: TyreState["compound"]) {
  if (compound === "SOFT") return "#ef4444";
  if (compound === "MEDIUM") return "#eab308";
  return "#f5f5f5";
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
  context.lineWidth = 18;
  context.strokeStyle = "rgba(255,255,255,0.16)";
  context.stroke();

  drawSmoothClosedPath(context, points, projector);
  context.lineWidth = 10;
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
  context.font = "700 12px Inter, Arial, sans-serif";

  const textWidth = context.measureText(label).width;
  const x = point.x + 14;
  const y = point.y - 20;
  const padX = 8;

  context.fillStyle = "rgba(10,12,18,0.92)";
  context.beginPath();
  context.roundRect(x, y, textWidth + padX * 2, 22, 8);
  context.fill();

  context.fillStyle = "rgba(255,255,255,0.96)";
  context.fillText(label, x + padX, y + 15);
  context.restore();
}

function drawCarDot(
  context: CanvasRenderingContext2D,
  point: CanvasPoint,
  color: string,
  label: string
) {
  context.save();

  context.beginPath();
  context.fillStyle = "rgba(255,255,255,0.10)";
  context.arc(point.x, point.y, 14, 0, Math.PI * 2);
  context.fill();

  context.beginPath();
  context.fillStyle = color;
  context.arc(point.x, point.y, 10.5, 0, Math.PI * 2);
  context.fill();

  context.beginPath();
  context.lineWidth = 2;
  context.strokeStyle = "rgba(255,255,255,0.22)";
  context.arc(point.x, point.y, 10.5, 0, Math.PI * 2);
  context.stroke();

  context.restore();

  drawLabel(context, point, label);
}

export function RaceReplayCanvas({
  driverA,
  driverB,
  colorA,
  colorB,
  scoreA,
  scoreB,
  p50A,
  p50B,
  bestPitA,
  bestPitB,
  track,
  planA,
  planB,
}: RaceReplayCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const animationRef = useRef<number | null>(null);

  const [leader, setLeader] = useState<string>("Loading");
  const [lap, setLap] = useState<number>(1);
  const [eventText, setEventText] = useState<string>("Race running");
  const [tyreA, setTyreA] = useState<TyreState>({ compound: "HARD", wear: 0.08 });
  const [tyreB, setTyreB] = useState<TyreState>({ compound: "HARD", wear: 0.08 });

  const paceFactor = useMemo(() => {
    if (
      scoreA === undefined ||
      scoreB === undefined ||
      p50A === undefined ||
      p50B === undefined
    ) {
      return { a: 1, b: 1 };
    }

    const scoreDelta = scoreB - scoreA;
    const paceDelta = p50B - p50A;

    const aBoost = clamp(
      1 +
        (scoreDelta > 0 ? scoreDelta / 8000 : 0) +
        (paceDelta > 0 ? paceDelta / 8000 : 0),
      0.965,
      1.045
    );

    const bBoost = clamp(
      1 +
        (scoreDelta < 0 ? -scoreDelta / 8000 : 0) +
        (paceDelta < 0 ? -paceDelta / 8000 : 0),
      0.965,
      1.045
    );

    return { a: aBoost, b: bBoost };
  }, [scoreA, scoreB, p50A, p50B]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const context = canvas.getContext("2d");
    if (!context) return;

    const dpr = window.devicePixelRatio || 1;

    let width = canvas.clientWidth;
    let height = canvas.clientHeight;

    function setupCanvas() {
      if (!canvas || !context) return;

      width = canvas.clientWidth;
      height = canvas.clientHeight;

      canvas.width = width * dpr;
      canvas.height = height * dpr;

      context.setTransform(1, 0, 0, 1, 0, 0);
      context.scale(dpr, dpr);
    }

    setupCanvas();

    let progressA = 0.03;
    let progressB = 0.0;
    let lapA = 1;
    let lapB = 1;

    let pitFramesA = 0;
    let pitFramesB = 0;
    let pitDoneA = false;
    let pitDoneB = false;

    const baseSpeed = 0.00195;
    const pitDurationFrames = 110;

    const render = () => {
      const projector = createProjector(track.layout, width, height);

      context.clearRect(0, 0, width, height);

      const bg = context.createLinearGradient(0, 0, 0, height);
      bg.addColorStop(0, "#0b0d14");
      bg.addColorStop(1, "#111524");
      context.fillStyle = bg;
      context.fillRect(0, 0, width, height);

      drawTrack(context, track.layout, projector);

      const sfT = 1.03;
      const p1 = getPathPoint(track.layout, sfT, projector);
      const p2 = getPathPoint(track.layout, sfT + 0.005, projector);

      const dx = p2.x - p1.x;
      const dy = p2.y - p1.y;
      const norm = Math.max(Math.hypot(dx, dy), 0.0001);
      const nx = -dy / norm;
      const ny = dx / norm;

      context.save();
      context.strokeStyle = "rgba(255,255,255,0.92)";
      context.lineWidth = 3;
      context.beginPath();
      context.moveTo(p1.x - nx * 10, p1.y - ny * 10);
      context.lineTo(p1.x + nx * 10, p1.y + ny * 10);
      context.stroke();
      context.restore();

      if (!pitDoneA && planA.pitLaps[0] && lapA >= planA.pitLaps[0]) {
        pitFramesA = pitDurationFrames;
        pitDoneA = true;
        setEventText(`${driverA} pit stop`);
      }

      if (!pitDoneB && planB.pitLaps[0] && lapB >= planB.pitLaps[0]) {
        pitFramesB = pitDurationFrames;
        pitDoneB = true;
        setEventText(`${driverB} pit stop`);
      }

      const tyreStateA = getWearFromRacePlan(planA, lapA, progressA);
      const tyreStateB = getWearFromRacePlan(planB, lapB, progressB);

      const tyrePenaltyA = 1 - tyreStateA.wear * 0.06;
      const tyrePenaltyB = 1 - tyreStateB.wear * 0.06;

      if (pitFramesA > 0) {
        pitFramesA -= 1;
        progressA += 0.00035;
      } else {
        progressA += baseSpeed * paceFactor.a * tyrePenaltyA;
      }

      if (pitFramesB > 0) {
        pitFramesB -= 1;
        progressB += 0.00035;
      } else {
        progressB += baseSpeed * paceFactor.b * tyrePenaltyB;
      }

      if (progressA > 1) {
        progressA -= 1;
        lapA += 1;
      }

      if (progressB > 1) {
        progressB -= 1;
        lapB += 1;
      }

      const nextTyreStateA = getWearFromRacePlan(planA, lapA, progressA);
      const nextTyreStateB = getWearFromRacePlan(planB, lapB, progressB);

      setTyreA({
        compound: nextTyreStateA.compound,
        wear: nextTyreStateA.wear,
      });

      setTyreB({
        compound: nextTyreStateB.compound,
        wear: nextTyreStateB.wear,
      });

      const pointA = getPathPoint(track.layout, progressA, projector);
      const pointB = getPathPoint(track.layout, progressB, projector);

      drawCarDot(context, pointA, colorA, driverA);
      drawCarDot(context, pointB, colorB, driverB);

      const totalA = lapA + progressA;
      const totalB = lapB + progressB;
      const leaderNow = totalA > totalB ? driverA : totalB > totalA ? driverB : "Tie";

      setLeader(leaderNow);
      setLap(Math.max(lapA, lapB));

      if (pitFramesA <= 0 && pitFramesB <= 0) {
        setEventText("Race running");
      }

      animationRef.current = requestAnimationFrame(render);
    };

    render();

    const onResize = () => setupCanvas();
    window.addEventListener("resize", onResize);

    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
      window.removeEventListener("resize", onResize);
    };
  }, [colorA, colorB, driverA, driverB, paceFactor, track, planA, planB]);

  return (
    <div className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
      <div className="mb-6 grid gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
            Leader
          </p>
          <p className="mt-3 text-2xl font-semibold text-white">{leader}</p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
            Simulated lap
          </p>
          <p className="mt-3 text-2xl font-semibold text-white">{lap}</p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-xs uppercase tracking-[0.25em] text-zinc-500">
            Event
          </p>
          <p className="mt-3 text-2xl font-semibold text-white">{eventText}</p>
        </div>
      </div>

      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Replay
          </p>
          <h3 className="mt-2 text-2xl font-semibold text-white">
            Live battle map
          </h3>
          <p className="mt-2 text-sm text-zinc-400">
            Minimal circuit map focused on driver tracking and duel readability.
          </p>
        </div>

        <div className="rounded-full border border-white/10 bg-black/20 px-4 py-2 text-sm text-zinc-300">
          Pit A: {bestPitA ?? "N/A"} · Pit B: {bestPitB ?? "N/A"}
        </div>
      </div>

      <div className="mb-4 grid gap-4 md:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <div className="flex items-center justify-between gap-4">
            <p className="text-sm font-medium text-white">{driverA}</p>
            <div
              className="h-3 w-3 rounded-full"
              style={{ backgroundColor: colorA }}
            />
          </div>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/10">
            <div
              className="h-full rounded-full"
              style={{
                width: `${Math.round(tyreA.wear * 100)}%`,
                backgroundColor: getTyreColor(tyreA.compound),
              }}
            />
          </div>
          <p className="mt-2 text-sm text-zinc-400">
            {tyreA.compound} · wear {Math.round(tyreA.wear * 100)}%
          </p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <div className="flex items-center justify-between gap-4">
            <p className="text-sm font-medium text-white">{driverB}</p>
            <div
              className="h-3 w-3 rounded-full"
              style={{ backgroundColor: colorB }}
            />
          </div>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/10">
            <div
              className="h-full rounded-full"
              style={{
                width: `${Math.round(tyreB.wear * 100)}%`,
                backgroundColor: getTyreColor(tyreB.compound),
              }}
            />
          </div>
          <p className="mt-2 text-sm text-zinc-400">
            {tyreB.compound} · wear {Math.round(tyreB.wear * 100)}%
          </p>
        </div>
      </div>

      <canvas
        ref={canvasRef}
        className="h-[460px] w-full rounded-[1.5rem] border border-white/10 bg-black/20"
      />

      <p className="mt-4 text-sm text-zinc-500">
        This replay is a didactic visualization based on exported simulation
        outputs, not official telemetry.
      </p>
    </div>
  );
}