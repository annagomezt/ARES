export type FinalReport = {
  generated_at_utc: string;
  dataset: {
    dataset_id: string;
    parameters: {
      season?: number;
      round?: number;
      driver_id?: string;
      [key: string]: unknown;
    };
    raw_summary?: Record<string, unknown>;
    processing_row_counts?: Record<string, unknown>;
    processing_policy?: Record<string, unknown>;
  };
  model: {
    model_version?: string;
    selected_model?: string;
    dummy_summary?: {
      mae_mean?: number;
      rmse_mean?: number;
      r2_mean?: number;
    };
    rf_summary?: {
      mae_mean?: number;
      rmse_mean?: number;
      r2_mean?: number;
    };
    features?: string[];
  };
  simulation: {
    sim_version: string;
    N?: number;
    seed?: number;
    alpha?: number;
    decision_rule?: string;
    recommended_strategy?: string;
    top3?: Array<{
      strategy: string;
      score: number;
      p50: number;
      p90: number;
    }>;
    pit_optimizer?: {
      best_pit_lap?: number;
      window?: {
        start?: number;
        end?: number;
      };
    };
    safety_car_model?: Record<string, unknown>;
    sc_summary?: {
      nominal_prob?: number;
      clear_prob?: number;
      high_prob?: number;
      duration_laps?: number;
      penalty_per_lap_s?: number;
    };
    tyre_plan?: {
      mode?: string;
      start_compound?: string;
      stints?: Array<{
        stint: number;
        compound: string;
        laps?: number | null;
      }>;
      pit_reference?: {
        best_pit_lap?: number | null;
        window?: {
          start?: number;
          end?: number;
        } | null;
      };
      assumptions?: {
        data_limitations?: string;
        mapping?: string;
      };
      notes?: string[];
    };
  };
  artifacts?: {
    decision_report?: string | null;
    simulation_results?: string | null;
    mc_hist_png?: string | null;
    mc_box_png?: string | null;
    pit_optimizer_png?: string | null;
  };
};