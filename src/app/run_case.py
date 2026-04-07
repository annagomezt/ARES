import os
import argparse
from pathlib import Path

from pipeline_runner import run_pipeline, ARESRunError


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", required=True, type=int)
    parser.add_argument("--round", required=True, type=int)
    parser.add_argument("--driver", required=True, type=str)
    parser.add_argument("--mc-n", default=20000, type=int)
    parser.add_argument("--mc-seed", default=42, type=int)
    parser.add_argument("--alpha", default=0.35, type=float)
    parser.add_argument("--sc-prob", default=0.12, type=float)
    parser.add_argument("--sc-duration", default=6, type=int)
    parser.add_argument("--sc-penalty", default=3.0, type=float)

    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[2]

    os.environ["ARES_SEASON"] = str(args.season)
    os.environ["ARES_ROUND"] = str(args.round)
    os.environ["ARES_DRIVER"] = str(args.driver)
    os.environ["ARES_MC_N"] = str(args.mc_n)
    os.environ["ARES_MC_SEED"] = str(args.mc_seed)
    os.environ["ARES_ALPHA"] = str(args.alpha)
    os.environ["ARES_SC_PROB"] = str(args.sc_prob)
    os.environ["ARES_SC_DURATION_LAPS"] = str(args.sc_duration)
    os.environ["ARES_SC_PENALTY_PER_LAP"] = str(args.sc_penalty)

    try:
        run_pipeline(project_root)
        print("ARES run completed successfully.")
    except ARESRunError as e:
        print(str(e))
        raise


if __name__ == "__main__":
    main()