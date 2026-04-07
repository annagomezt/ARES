export type RunIndexItem = {
  season: number | string;
  round: number | string;
  driver_id: string;
  dataset_id: string;
  sim_version: string;
  path: string;
};

export type RunsIndex = {
  runs: RunIndexItem[];
};