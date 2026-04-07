import Image from "next/image";
import { getDriverMeta } from "@/lib/drivers";

type CompareDriverCardProps = {
  driverId: string;
  title: string;
  strategy: string;
  bestPit: string;
  tyrePlan: string;
  score: string;
};

export function CompareDriverCard({
  driverId,
  title,
  strategy,
  bestPit,
  tyrePlan,
  score,
}: CompareDriverCardProps) {
  const meta = getDriverMeta(driverId);

  return (
    <div
      className="overflow-hidden rounded-[2rem] border bg-white/[0.03] p-6"
      style={{
        borderColor: `${meta?.color ?? "#ffffff"}22`,
        boxShadow: meta?.color
          ? `0 0 0 1px ${meta.color}10, inset 0 1px 0 rgba(255,255,255,0.03)`
          : undefined,
      }}
    >
      <p className="text-xs uppercase tracking-[0.35em] text-orange-400">
        {title}
      </p>

      <div className="mt-5 flex items-start justify-between gap-4">
        <div className="flex min-w-0 items-center gap-4">
          <div
            className="flex h-16 w-16 items-center justify-center rounded-full border bg-white/[0.03]"
            style={{
              borderColor: meta?.color ?? "rgba(255,255,255,0.12)",
            }}
          >
            {meta?.image ? (
              <div className="relative h-12 w-12 overflow-hidden rounded-full">
                <Image
                  src={meta.image}
                  alt={meta.name ?? driverId}
                  fill
                  sizes="48px"
                  className="object-cover"
                />
              </div>
            ) : (
              <span className="text-sm font-semibold text-white">
                {meta?.initials ?? driverId.slice(0, 2).toUpperCase()}
              </span>
            )}
          </div>

          <div className="min-w-0">
            <h2 className="truncate text-3xl font-semibold text-white">
              {meta?.name ?? driverId}
            </h2>

            <div className="mt-2 flex flex-wrap items-center gap-2">
              <span className="text-zinc-400">{meta?.team ?? "Unknown team"}</span>

              {meta?.flagImage ? (
                <div
                  className="flex h-7 w-7 items-center justify-center rounded-full border bg-white/[0.03]"
                  style={{
                    borderColor: meta?.color ?? "rgba(255,255,255,0.12)",
                  }}
                >
                  <div className="relative h-5 w-5 overflow-hidden rounded-full">
                    <Image
                      src={meta.flagImage}
                      alt={meta.country ?? meta.name ?? driverId}
                      fill
                      sizes="20px"
                      className="object-cover"
                    />
                  </div>
                </div>
              ) : meta?.country ? (
                <span className="text-xs text-zinc-500">{meta.country}</span>
              ) : null}
            </div>
          </div>
        </div>

        <div
          className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl text-base font-semibold text-black"
          style={{ backgroundColor: meta?.color ?? "#ffffff" }}
        >
          {meta?.initials ?? driverId.slice(0, 2).toUpperCase()}
        </div>
      </div>

      <div className="mt-6 grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
            Strategy
          </p>
          <p className="mt-2 text-sm font-medium text-white">{strategy}</p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
            Best pit
          </p>
          <p className="mt-2 text-sm font-medium text-white">{bestPit}</p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
            Tyre plan
          </p>
          <p className="mt-2 text-sm font-medium text-white">{tyrePlan}</p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
          <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">
            Score
          </p>
          <p className="mt-2 text-xl font-semibold text-white">{score}</p>
        </div>
      </div>
    </div>
  );
}