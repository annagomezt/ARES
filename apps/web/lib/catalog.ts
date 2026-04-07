export const AVAILABLE_SEASONS = ["2023", "2024", "2025", "2026"];

export const AVAILABLE_ROUNDS = Array.from({ length: 24 }, (_, i) =>
  String(i + 1)
);

export type CatalogDriver = {
  id: string;
  label: string;
};

export function getSeasonAccentColor(season: string) {
  const color: Record<string, string> = {
    "2023": "#2563eb",
    "2024": "#ff8000",
    "2025": "#ff8000",
    "2026": "#9ca3af",
  };

  return color[season] ?? "#ffffff";
}

export const CATALOG_DRIVERS_2026: CatalogDriver[] = [
  { id: "norris", label: "Lando Norris" },
  { id: "piastri", label: "Oscar Piastri" },
  { id: "russell", label: "George Russell" },
  { id: "antonelli", label: "Kimi Antonelli" },
  { id: "verstappen", label: "Max Verstappen" },
  { id: "hadjar", label: "Isack Hadjar" },
  { id: "leclerc", label: "Charles Leclerc" },
  { id: "hamilton", label: "Lewis Hamilton" },
  { id: "albon", label: "Alexander Albon" },
  { id: "sainz", label: "Carlos Sainz Jr" },
  { id: "lawson", label: "Liam Lawson" },
  { id: "lindblad", label: "Arvid Lindblad" },
  { id: "alonso", label: "Fernando Alonso" },
  { id: "stroll", label: "Lance Stroll" },
  { id: "bearman", label: "Oliver Bearman" },
  { id: "ocon", label: "Esteban Ocon" },
  { id: "hulkenberg", label: "Nico Hulkenberg" },
  { id: "bortoleto", label: "Gabriel Bortoleto" },
  { id: "gasly", label: "Pierre Gasly" },
  { id: "colapinto", label: "Franco Colapinto" },
  { id: "perez", label: "Sergio Pérez" },
  { id: "bottas", label: "Valtteri Bottas" },
];

export function getCatalogDriversBySeason(_season: string): CatalogDriver[] {
  return CATALOG_DRIVERS_2026;
}

export type RoundDisplay = {
  title: string;
  date?: string;
  flagImage?: string;
  accentColor?: string;
};

const ROUND_DETAILS_2023: Record<string, RoundDisplay> = {
  "1": { title: "R1 — Bahrain Grand Prix", date: "2023-03-05", flagImage: "/flags/bh.png", accentColor: "#ef4444" },
  "2": { title: "R2 — Saudi Arabian Grand Prix", date: "2023-03-19", flagImage: "/flags/saudi.png", accentColor: "#16a34a" },
  "3": { title: "R3 — Australian Grand Prix", date: "2023-04-02", flagImage: "/flags/au.png", accentColor: "#1d4ed8" },
  "4": { title: "R4 — Azerbaijan Grand Prix", date: "2023-04-30", flagImage: "/flags/az.png", accentColor: "#06b6d4" },
  "5": { title: "R5 — Miami Grand Prix", date: "2023-05-07", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "6": { title: "R6 — Monaco Grand Prix", date: "2023-05-28", flagImage: "/flags/mc.png", accentColor: "#ef4444" },
  "7": { title: "R7 — Spanish Grand Prix", date: "2023-06-04", flagImage: "/flags/es.png", accentColor: "#dc2626" },
  "8": { title: "R8 — Canadian Grand Prix", date: "2023-06-18", flagImage: "/flags/ca.png", accentColor: "#dc2626" },
  "9": { title: "R9 — Austrian Grand Prix", date: "2023-07-02", flagImage: "/flags/at.png", accentColor: "#dc2626" },
  "10": { title: "R10 — British Grand Prix", date: "2023-07-09", flagImage: "/flags/gb.png", accentColor: "#2563eb" },
  "11": { title: "R11 — Hungarian Grand Prix", date: "2023-07-23", flagImage: "/flags/hu.png", accentColor: "#16a34a" },
  "12": { title: "R12 — Belgian Grand Prix", date: "2023-07-30", flagImage: "/flags/be.png", accentColor: "#f59e0b" },
  "13": { title: "R13 — Dutch Grand Prix", date: "2023-08-27", flagImage: "/flags/nl.png", accentColor: "#f59e0b" },
  "14": { title: "R14 — Italian Grand Prix", date: "2023-09-03", flagImage: "/flags/it.png", accentColor: "#06b6d4" },
  "15": { title: "R15 — Singapore Grand Prix", date: "2023-09-17", flagImage: "/flags/singapore.png", accentColor: "#dc2626" },
  "16": { title: "R16 — Japanese Grand Prix", date: "2023-09-24", flagImage: "/flags/jp.png", accentColor: "#ef4444" },
  "17": { title: "R17 — Qatar Grand Prix", date: "2023-10-08", flagImage: "/flags/qa.png", accentColor: "#8b5cf6" },
  "18": { title: "R18 — United States Grand Prix", date: "2023-10-22", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "19": { title: "R19 — Mexico City Grand Prix", date: "2023-10-29", flagImage: "/flags/mx.png", accentColor: "#16a34a" },
  "20": { title: "R20 — São Paulo Grand Prix", date: "2023-11-05", flagImage: "/flags/br.png", accentColor: "#16a34a" },
  "21": { title: "R21 — Las Vegas Grand Prix", date: "2023-11-18", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "22": { title: "R22 — Abu Dhabi Grand Prix", date: "2023-11-26", flagImage: "/flags/ae.png", accentColor: "#16a34a" },
};

const ROUND_DETAILS_2024: Record<string, RoundDisplay> = {
  "1": { title: "R1 — Bahrain Grand Prix", date: "2024-03-02", flagImage: "/flags/bh.png", accentColor: "#ef4444" },
  "2": { title: "R2 — Saudi Arabian Grand Prix", date: "2024-03-09", flagImage: "/flags/saudi.png", accentColor: "#16a34a" },
  "3": { title: "R3 — Australian Grand Prix", date: "2024-03-24", flagImage: "/flags/au.png", accentColor: "#1d4ed8" },
  "4": { title: "R4 — Japanese Grand Prix", date: "2024-04-07", flagImage: "/flags/jp.png", accentColor: "#ef4444" },
  "5": { title: "R5 — Chinese Grand Prix", date: "2024-04-21", flagImage: "/flags/cn.png", accentColor: "#dc2626" },
  "6": { title: "R6 — Miami Grand Prix", date: "2024-05-05", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "7": { title: "R7 — Emilia Romagna Grand Prix", date: "2024-05-19", flagImage: "/flags/it.png", accentColor: "#06b6d4" },
  "8": { title: "R8 — Monaco Grand Prix", date: "2024-05-26", flagImage: "/flags/mc.png", accentColor: "#ef4444" },
  "9": { title: "R9 — Canadian Grand Prix", date: "2024-06-09", flagImage: "/flags/ca.png", accentColor: "#dc2626" },
  "10": { title: "R10 — Spanish Grand Prix", date: "2024-06-23", flagImage: "/flags/es.png", accentColor: "#dc2626" },
  "11": { title: "R11 — Austrian Grand Prix", date: "2024-06-30", flagImage: "/flags/at.png", accentColor: "#dc2626" },
  "12": { title: "R12 — British Grand Prix", date: "2024-07-07", flagImage: "/flags/gb.png", accentColor: "#2563eb" },
  "13": { title: "R13 — Hungarian Grand Prix", date: "2024-07-21", flagImage: "/flags/hu.png", accentColor: "#16a34a" },
  "14": { title: "R14 — Belgian Grand Prix", date: "2024-07-28", flagImage: "/flags/be.png", accentColor: "#f59e0b" },
  "15": { title: "R15 — Dutch Grand Prix", date: "2024-08-25", flagImage: "/flags/nl.png", accentColor: "#f59e0b" },
  "16": { title: "R16 — Italian Grand Prix", date: "2024-09-01", flagImage: "/flags/it.png", accentColor: "#06b6d4" },
  "17": { title: "R17 — Azerbaijan Grand Prix", date: "2024-09-15", flagImage: "/flags/az.png", accentColor: "#06b6d4" },
  "18": { title: "R18 — Singapore Grand Prix", date: "2024-09-22", flagImage: "/flags/singapore.png", accentColor: "#dc2626" },
  "19": { title: "R19 — United States Grand Prix", date: "2024-10-20", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "20": { title: "R20 — Mexico City Grand Prix", date: "2024-10-27", flagImage: "/flags/mx.png", accentColor: "#16a34a" },
  "21": { title: "R21 — São Paulo Grand Prix", date: "2024-11-03", flagImage: "/flags/br.png", accentColor: "#16a34a" },
  "22": { title: "R22 — Las Vegas Grand Prix", date: "2024-11-23", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "23": { title: "R23 — Qatar Grand Prix", date: "2024-12-01", flagImage: "/flags/qa.png", accentColor: "#8b5cf6" },
  "24": { title: "R24 — Abu Dhabi Grand Prix", date: "2024-12-08", flagImage: "/flags/ae.png", accentColor: "#16a34a" },
};

const ROUND_DETAILS_2025: Record<string, RoundDisplay> = {
  "1": { title: "R1 — Australian Grand Prix", date: "2025-03-16", flagImage: "/flags/au.png", accentColor: "#1d4ed8" },
  "2": { title: "R2 — Chinese Grand Prix", date: "2025-03-23", flagImage: "/flags/cn.png", accentColor: "#dc2626" },
  "3": { title: "R3 — Japanese Grand Prix", date: "2025-04-06", flagImage: "/flags/jp.png", accentColor: "#ef4444" },
  "4": { title: "R4 — Bahrain Grand Prix", date: "2025-04-13", flagImage: "/flags/bh.png", accentColor: "#ef4444" },
  "5": { title: "R5 — Saudi Arabian Grand Prix", date: "2025-04-20", flagImage: "/flags/saudi.png", accentColor: "#16a34a" },
  "6": { title: "R6 — Miami Grand Prix", date: "2025-05-04", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "7": { title: "R7 — Emilia Romagna Grand Prix", date: "2025-05-18", flagImage: "/flags/it.png", accentColor: "#06b6d4" },
  "8": { title: "R8 — Monaco Grand Prix", date: "2025-05-25", flagImage: "/flags/mc.png", accentColor: "#ef4444" },
  "9": { title: "R9 — Spanish Grand Prix", date: "2025-06-01", flagImage: "/flags/es.png", accentColor: "#dc2626" },
  "10": { title: "R10 — Canadian Grand Prix", date: "2025-06-15", flagImage: "/flags/ca.png", accentColor: "#dc2626" },
  "11": { title: "R11 — Austrian Grand Prix", date: "2025-06-29", flagImage: "/flags/at.png", accentColor: "#dc2626" },
  "12": { title: "R12 — British Grand Prix", date: "2025-07-06", flagImage: "/flags/gb.png", accentColor: "#2563eb" },
  "13": { title: "R13 — Belgian Grand Prix", date: "2025-07-27", flagImage: "/flags/be.png", accentColor: "#f59e0b" },
  "14": { title: "R14 — Hungarian Grand Prix", date: "2025-08-03", flagImage: "/flags/hu.png", accentColor: "#16a34a" },
  "15": { title: "R15 — Dutch Grand Prix", date: "2025-08-31", flagImage: "/flags/nl.png", accentColor: "#f59e0b" },
  "16": { title: "R16 — Italian Grand Prix", date: "2025-09-07", flagImage: "/flags/it.png", accentColor: "#06b6d4" },
  "17": { title: "R17 — Azerbaijan Grand Prix", date: "2025-09-21", flagImage: "/flags/az.png", accentColor: "#06b6d4" },
  "18": { title: "R18 — Singapore Grand Prix", date: "2025-10-05", flagImage: "/flags/singapore.png", accentColor: "#dc2626" },
  "19": { title: "R19 — United States Grand Prix", date: "2025-10-19", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "20": { title: "R20 — Mexico City Grand Prix", date: "2025-10-26", flagImage: "/flags/mx.png", accentColor: "#16a34a" },
  "21": { title: "R21 — São Paulo Grand Prix", date: "2025-11-09", flagImage: "/flags/br.png", accentColor: "#16a34a" },
  "22": { title: "R22 — Las Vegas Grand Prix", date: "2025-11-22", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "23": { title: "R23 — Qatar Grand Prix", date: "2025-11-30", flagImage: "/flags/qa.png", accentColor: "#8b5cf6" },
  "24": { title: "R24 — Abu Dhabi Grand Prix", date: "2025-12-07", flagImage: "/flags/ae.png", accentColor: "#16a34a" },
};

const ROUND_DETAILS_2026: Record<string, RoundDisplay> = {
  "1": { title: "R1 — Australian Grand Prix", date: "2026-03-08", flagImage: "/flags/au.png", accentColor: "#1d4ed8" },
  "2": { title: "R2 — Chinese Grand Prix", date: "2026-03-15", flagImage: "/flags/cn.png", accentColor: "#dc2626" },
  "3": { title: "R3 — Japanese Grand Prix", date: "2026-03-29", flagImage: "/flags/jp.png", accentColor: "#ef4444" },
  "4": { title: "R4 — (Bahrain - Canceled)", date: "2026-04-12", flagImage: "/flags/bh.png", accentColor: "#ef4444" },
  "5": { title: "R5 — (Saudi Arabian - Canceled)", date: "2026-04-19", flagImage: "/flags/saudi.png", accentColor: "#16a34a" },
  "6": { title: "R6 — Miami Grand Prix", date: "2026-05-03", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "7": { title: "R7 — Canadian Grand Prix", date: "2026-05-24", flagImage: "/flags/ca.png", accentColor: "#dc2626" },
  "8": { title: "R8 — Monaco Grand Prix", date: "2026-06-07", flagImage: "/flags/mc.png", accentColor: "#ef4444" },
  "9": { title: "R9 — Barcelona-Catalunya Grand Prix", date: "2026-06-14", flagImage: "/flags/es.png", accentColor: "#f59e0b" },
  "10": { title: "R10 — Austrian Grand Prix", date: "2026-06-28", flagImage: "/flags/at.png", accentColor: "#dc2626" },
  "11": { title: "R11 — British Grand Prix", date: "2026-07-05", flagImage: "/flags/gb.png", accentColor: "#2563eb" },
  "12": { title: "R12 — Belgian Grand Prix", date: "2026-07-19", flagImage: "/flags/be.png", accentColor: "#f59e0b" },
  "13": { title: "R13 — Hungarian Grand Prix", date: "2026-07-26", flagImage: "/flags/hu.png", accentColor: "#16a34a" },
  "14": { title: "R14 — Dutch Grand Prix", date: "2026-08-23", flagImage: "/flags/nl.png", accentColor: "#f59e0b" },
  "15": { title: "R15 — Italian Grand Prix", date: "2026-09-06", flagImage: "/flags/it.png", accentColor: "#06b6d4" },
  "16": { title: "R16 — Spanish Grand Prix", date: "2026-09-13", flagImage: "/flags/es.png", accentColor: "#dc2626" },
  "17": { title: "R17 — Azerbaijan Grand Prix", date: "2026-09-27", flagImage: "/flags/az.png", accentColor: "#06b6d4" },
  "18": { title: "R18 — Singapore Grand Prix", date: "2026-10-11", flagImage: "/flags/singapore.png", accentColor: "#dc2626" },
  "19": { title: "R19 — United States Grand Prix", date: "2026-10-25", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "20": { title: "R20 — Mexico City Grand Prix", date: "2026-11-01", flagImage: "/flags/mx.png", accentColor: "#16a34a" },
  "21": { title: "R21 — São Paulo Grand Prix", date: "2026-11-08", flagImage: "/flags/br.png", accentColor: "#16a34a" },
  "22": { title: "R22 — Las Vegas Grand Prix", date: "2026-11-21", flagImage: "/flags/us.png", accentColor: "#2563eb" },
  "23": { title: "R23 — Qatar Grand Prix", date: "2026-11-29", flagImage: "/flags/qa.png", accentColor: "#8b5cf6" },
  "24": { title: "R24 — Abu Dhabi Grand Prix", date: "2026-12-06", flagImage: "/flags/ae.png", accentColor: "#16a34a" },
};

export function getRoundDisplay(season: string, round: string): RoundDisplay {
  const bySeason: Record<string, Record<string, RoundDisplay>> = {
    "2023": ROUND_DETAILS_2023,
    "2024": ROUND_DETAILS_2024,
    "2025": ROUND_DETAILS_2025,
    "2026": ROUND_DETAILS_2026,
  };

  return bySeason[season]?.[round] ?? { title: `R${round}` };
}