export type TrackPoint = {
  x: number;
  y: number;
};

export type TrackDefinition = {
  key: string;
  name: string;
  layout: TrackPoint[];
  pitLane?: TrackPoint[];
  isStylized?: boolean;
};

const premiumLayout: TrackPoint[] = [
  // reta principal
  { x: 0.72, y: 0.78 },
  { x: 0.64, y: 0.78 },
  { x: 0.56, y: 0.78 },
  { x: 0.48, y: 0.78 },
  { x: 0.40, y: 0.78 },
  { x: 0.33, y: 0.78 },

  // T1 / T2
  { x: 0.28, y: 0.77 },
  { x: 0.24, y: 0.74 },
  { x: 0.20, y: 0.72 },
  { x: 0.16, y: 0.69 },

  // subida esquerda
  { x: 0.12, y: 0.62 },
  { x: 0.11, y: 0.54 },
  { x: 0.12, y: 0.46 },
  { x: 0.14, y: 0.39 },

  // miolo superior esquerdo
  { x: 0.17, y: 0.31 },
  { x: 0.19, y: 0.23 },
  { x: 0.24, y: 0.17 },
  { x: 0.32, y: 0.12 },

  // topo longo
  { x: 0.39, y: 0.17 },
  { x: 0.45, y: 0.28 },
  { x: 0.49, y: 0.40 },
  { x: 0.53, y: 0.49 },

  // trecho central para a direita
  { x: 0.59, y: 0.51 },
  { x: 0.67, y: 0.50 },
  { x: 0.74, y: 0.43 },

  // topo direito
  { x: 0.83, y: 0.42 },
  { x: 0.89, y: 0.52 },

  // descida direita
  { x: 0.88, y: 0.61 },
  { x: 0.83, y: 0.71 },
  { x: 0.75, y: 0.74 },

  // retorno à reta
  { x: 0.73, y: 0.77 },
];

const premiumPitLane: TrackPoint[] = [
  { x: 0.71, y: 0.77 },
  { x: 0.69, y: 0.82 },
  { x: 0.63, y: 0.84 },
  { x: 0.56, y: 0.84 },
  { x: 0.49, y: 0.84 },
  { x: 0.42, y: 0.84 },
  { x: 0.35, y: 0.84 },
  { x: 0.30, y: 0.83 },
  { x: 0.28, y: 0.80 },
  { x: 0.31, y: 0.78 },
];

export const TRACKS: Record<string, TrackDefinition> = {
  premium: {
    key: "premium",
    name: "ARES Live Battle Map",
    layout: premiumLayout,
    pitLane: premiumPitLane,
    isStylized: true,
  },
};

export function getTrackByRound(
  _round?: string | number,
  _mode: "premium" | "real" = "premium"
) {
  return TRACKS.premium;
}