export const dynamic = "force-dynamic";
export const revalidate = 0;

import { getTrackByRound } from "@/lib/tracks";
import { RaceControlCanvas } from "@/components/dashboard/RaceControlCanvas"

export default function RacePage() {
  const track = getTrackByRound("1", "premium");

  const starters = [
    {
      driverId: "norris",
      label: "NOR",
      color: "#ff8000",
      team: "McLaren",
      compound: "MEDIUM" as const,
      pace: 1.012,
      pitLap: 14,
    },
    {
      driverId: "piastri",
      label: "PIA",
      color: "#ff8000",
      team: "McLaren",
      compound: "HARD" as const,
      pace: 1.008,
      pitLap: 18,
    },
    {
      driverId: "russell",
      label: "RUS",
      color: "#14b8a6",
      team: "Mercedes",
      compound: "MEDIUM" as const,
      pace: 1.004,
      pitLap: 15,
    },
    {
      driverId: "leclerc",
      label: "LEC",
      color: "#dc2626",
      team: "Ferrari",
      compound: "SOFT" as const,
      pace: 1.016,
      pitLap: 11,
    },
    {
      driverId: "verstappen",
      label: "VER",
      color: "#2563eb",
      team: "Red Bull",
      compound: "HARD" as const,
      pace: 1.006,
      pitLap: 19,
    },
  ];

  return (
    <main className="min-h-screen px-6 pb-20 pt-10 text-white">
      <div className="mx-auto max-w-7xl">
        <section className="rounded-[2rem] border border-white/10 bg-white/[0.03] p-8">
          <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
            Race control
          </p>

          <div className="mt-4 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-4xl">
              <h1 className="text-4xl font-semibold tracking-tight sm:text-6xl">
                Grand Prix replay,
                <span className="block text-zinc-500">multi-car simulation.</span>
              </h1>

              <p className="mt-5 max-w-3xl text-base leading-7 text-zinc-300 sm:text-lg">
                A live race view with multiple drivers, tyre wear, pit stops and
                event tracking in a single strategy control room.
              </p>
            </div>

            <div className="rounded-[1.75rem] border border-white/10 bg-black/20 p-4 lg:min-w-[320px]">
              <p className="text-xs uppercase tracking-[0.2em] text-zinc-500">
                Session
              </p>
              <p className="mt-2 text-lg font-semibold text-white">
                ARES Live Race
              </p>
              <p className="mt-1 text-sm text-zinc-400">
                5 drivers · pit simulation · event feed
              </p>
            </div>
          </div>
        </section>

        <section className="mt-8">
          <RaceControlCanvas track={track} starters={starters} />
        </section>
      </div>
    </main>
  );
}