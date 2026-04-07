"use client";

type BattleDriverSelectProps = {
  label: string;
  value: string;
  season: string;
  round: string;
  otherDriver: string;
  mode: "a" | "b";
  options: Array<{
    driver_id: string;
    label: string;
  }>;
};

export function BattleDriverSelect({
  label,
  value,
  season,
  round,
  otherDriver,
  mode,
  options,
}: BattleDriverSelectProps) {
  return (
    <div className="mt-4">
      <label className="mb-2 block text-xs uppercase tracking-[0.25em] text-zinc-500">
        {label}
      </label>

      <select
        value={value}
        onChange={(e) => {
          const selected = e.target.value;
          const href =
            mode === "a"
              ? `/battle?season=${season}&round=${round}&a=${selected}&b=${otherDriver}`
              : `/battle?season=${season}&round=${round}&a=${otherDriver}&b=${selected}`;

          window.location.href = href;
        }}
        className="w-full rounded-2xl border border-white/10 bg-black/20 px-4 py-3 text-sm text-white outline-none transition hover:border-white/20"
      >
        {options.map((option) => (
          <option key={option.driver_id} value={option.driver_id}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  );
}