import Image from "next/image";
import Link from "next/link";
import { getDriverMeta } from "@/lib/drivers";
import { RunIndexItem } from "@/types/runs-index";

type DriverCardProps = {
  run: RunIndexItem;
  isSelected?: boolean;
};

export function DriverCard({ run, isSelected = false }: DriverCardProps) {
  const meta = getDriverMeta(run.driver_id);

  const href = `/dashboard?season=${run.season}&round=${run.round}&driver=${run.driver_id}`;

  return (
    <div
      className={`rounded-[1.5rem] border p-4 transition ${
        isSelected
          ? "border-orange-400 bg-orange-500/10 shadow-[0_0_0_1px_rgba(251,146,60,0.2)]"
          : "border-white/10 bg-white/[0.03] hover:border-white/20 hover:bg-white/[0.05]"
      }`}
    >
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="relative h-16 w-16 overflow-hidden rounded-full border border-white/10 bg-black/20">
           {meta?.image ? (
              <Image
                src={meta.image}
                alt={meta.name}
                fill
                className="object-cover"
              />
            ) : (
              <div className="flex h-full w-full items-center justify-center bg-black/40 text-sm font-semibold text-zinc-300">
                {meta?.initials ?? run.driver_id.slice(0, 2).toUpperCase()}
              </div>
            )}
          </div>

          <div>
            <p className="text-xl font-semibold text-white">
              {meta?.name ?? run.driver_id}
            </p>
            <p className="text-sm text-zinc-400">{meta?.team ?? "Unknown team"}</p>
          </div>
        </div>

        <div
          className="flex h-12 w-12 items-center justify-center rounded-2xl text-sm font-semibold text-black"
          style={{ backgroundColor: meta?.color ?? "#ffffff" }}
        >
          {meta?.initials ?? run.driver_id.slice(0, 2).toUpperCase()}
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between gap-3">
        <div className="text-xs uppercase tracking-[0.25em] text-zinc-500">
          {isSelected ? "Currently selected" : `Season ${run.season} · R${run.round}`}
        </div>

        <Link
          href={href}
          className={`inline-flex rounded-full border px-5 py-3 text-sm transition ${
            isSelected
              ? "border-orange-400 bg-orange-500/15 text-orange-100"
              : "border-orange-500/30 text-zinc-100 hover:border-orange-400 hover:bg-orange-500/10"
          }`}
        >
          {isSelected ? "Selected" : `Select ${meta?.name ?? run.driver_id}`}
        </Link>
      </div>
    </div>
  );
}