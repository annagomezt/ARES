"use client";

import { RunAresButton } from "@/components/dashboard/RunAresButton";
import { SmartSelect } from "@/components/dashboard/SmartSelect";
import { getRoundDisplay, getSeasonAccentColor } from "@/lib/catalog";

type DriverOption = {
  driver_id: string;
  label: string;
  available: boolean;
  team?: string;
  color?: string;
  image?: string;
  initials?: string;
};

type DashboardSelectionPanelProps = {
  seasons: string[];
  rounds: string[];
  drivers: DriverOption[];
  selectedSeason: string;
  selectedRound: string;
  selectedDriver: string;
  monteCarloLabel: string;
  selectedDriverAvailable: boolean;
};

export function DashboardSelectionPanel({
  seasons,
  rounds,
  drivers,
  selectedSeason,
  selectedRound,
  selectedDriver,
  monteCarloLabel,
  selectedDriverAvailable,
}: DashboardSelectionPanelProps) {
  function goTo(next: {
    season?: string;
    round?: string;
    driver?: string;
  }) {
    const season = next.season ?? selectedSeason;
    const round = next.round ?? selectedRound;
    const driver = next.driver ?? selectedDriver;

    const params = new URLSearchParams();
    params.set("season", season);
    params.set("round", round);
    params.set("driver", driver);

    window.location.href = `/dashboard?${params.toString()}`;
  }

  return (
    <aside className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-6">
      <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
        Inputs
      </p>

      <h2 className="mt-3 text-2xl font-semibold">Selection panel</h2>

      <p className="mt-3 text-sm leading-7 text-zinc-400">
        Select season, round and driver first. The dashboard can browse the full
        catalog, even when the case has not been generated yet.
      </p>

      <div className="mt-6 space-y-4">
        <SmartSelect
          label="Season"
          value={selectedSeason}
          options={seasons.map((season) => ({
            value: season,
            label: season,
            initials: season.slice(-2),
            color: getSeasonAccentColor(season),
            available: true,
          }))}
          onChange={(value) => goTo({ season: value })}
        />

        <SmartSelect
          label="Race"
          value={selectedRound}
          options={rounds.map((round) => {
            const race = getRoundDisplay(selectedSeason, round);

            return {
              value: round,
              label: race.title,
              subtitle: race.date,
              flagImage: race.flagImage,
              color: race.accentColor,
              available: true,
            };
          })}
          onChange={(value) => goTo({ round: value })}
        />

        <SmartSelect
          label="Driver"
          value={selectedDriver}
          options={drivers.map((driver) => ({
            value: driver.driver_id,
            label: driver.label,
            subtitle: driver.team,
            available: driver.available,
            color: driver.color,
            image: driver.image,
            initials: driver.initials,
          }))}
          onChange={(value) => goTo({ driver: value })}
          searchable
        />

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <label className="text-xs uppercase tracking-[0.2em] text-zinc-500">
            Monte Carlo
          </label>

          <div className="mt-3 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200">
            {monteCarloLabel}
          </div>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 px-4 py-3">
          <p
            className={`text-sm ${
              selectedDriverAvailable ? "text-green-300" : "text-yellow-300"
            }`}
          >
            {selectedDriverAvailable
              ? "Run already available for this selection."
              : "This case has not been exported yet."}
          </p>
        </div>

        {selectedDriverAvailable ? (
          <button
            type="button"
            onClick={() =>
              goTo({
                season: selectedSeason,
                round: selectedRound,
                driver: selectedDriver,
              })
            }
            className="mt-2 w-full rounded-full border border-white/10 bg-white/[0.03] px-5 py-3 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.06]"
          >
            Open selected run
          </button>
        ) : null}

        <RunAresButton
          season={selectedSeason}
          round={selectedRound}
          driver={selectedDriver}
        />
      </div>
    </aside>
  );
}