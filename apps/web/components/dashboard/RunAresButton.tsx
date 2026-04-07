"use client";

import { useState } from "react";

type RunAresButtonProps = {
  season: string;
  round: string;
  driver: string;
  mcN?: number;
  mcSeed?: number;
  alpha?: number;
  scProb?: number;
  scDuration?: number;
  scPenalty?: number;
};

export function RunAresButton({
  season,
  round,
  driver,
  mcN = 20000,
  mcSeed = 42,
  alpha = 0.35,
  scProb = 0.12,
  scDuration = 6,
  scPenalty = 3.0,
}: RunAresButtonProps) {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function handleRun() {
    try {
      setLoading(true);
      setMessage("Running ARES...");

      const response = await fetch("/api/run-ares", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          season,
          round,
          driver,
          mcN,
          mcSeed,
          alpha,
          scProb,
          scDuration,
          scPenalty,
        }),
      });

      const data = await response.json();

      if (!response.ok || !data.ok) {
        throw new Error(data.message || "Failed to run ARES.");
      }

      setMessage("Run completed. Reloading...");
      window.location.href = `/dashboard?season=${season}&round=${round}&driver=${driver}`;
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mt-2">
      <button
        type="button"
        disabled={loading}
        onClick={handleRun}
        className={`w-full rounded-full px-5 py-3 text-sm font-medium transition ${
          loading
            ? "cursor-not-allowed bg-zinc-700 text-zinc-300"
            : "bg-orange-500 text-black hover:bg-orange-400"
        }`}
      >
        {loading ? "Running ARES..." : "Run ARES"}
      </button>

      {message ? (
        <p className="mt-3 text-sm text-zinc-400">{message}</p>
      ) : null}
    </div>
  );
}