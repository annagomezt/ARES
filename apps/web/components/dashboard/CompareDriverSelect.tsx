"use client";

import Image from "next/image";
import Link from "next/link";
import { useMemo, useRef, useState, useEffect } from "react";
import { ChevronDown } from "lucide-react";
import { getDriverMeta } from "@/lib/drivers";

type DriverOption = {
  value: string;
  label: string;
};

type CompareDriverSelectProps = {
  label: string;
  value: string;
  options: DriverOption[];
  season: string;
  round: string;
  fixedDriverId: string;
  target: "a" | "b";
};

export function CompareDriverSelect({
  label,
  value,
  options,
  season,
  round,
  fixedDriverId,
  target,
}: CompareDriverSelectProps) {
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (!rootRef.current) return;
      if (!rootRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const selected = useMemo(
    () => options.find((option) => option.value === value) ?? options[0],
    [options, value]
  );

  const selectedMeta = getDriverMeta(selected?.value ?? value);

  function buildHref(changedDriverId: string) {
    if (target === "a") {
      return `/compare?season=${season}&round=${round}&a=${changedDriverId}&b=${fixedDriverId}`;
    }

    return `/compare?season=${season}&round=${round}&a=${fixedDriverId}&b=${changedDriverId}`;
  }

  return (
    <div ref={rootRef} className="relative">
      <p className="mb-3 text-xs uppercase tracking-[0.35em] text-zinc-500">
        {label}
      </p>

      <button
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        className="flex w-full items-center justify-between rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-4 text-left transition hover:bg-white/[0.05]"
      >
        <div className="flex min-w-0 items-center gap-3">
          <div
            className="flex h-11 w-11 items-center justify-center rounded-full border bg-white/[0.03]"
            style={{
              borderColor: selectedMeta?.color ?? "rgba(255,255,255,0.12)",
            }}
          >
            {selectedMeta?.image ? (
              <div className="relative h-9 w-9 overflow-hidden rounded-full">
                <Image
                  src={selectedMeta.image}
                  alt={selectedMeta.name ?? selected.value}
                  fill
                  sizes="36px"
                  className="object-cover"
                />
              </div>
            ) : (
              <span className="text-xs font-semibold text-white">
                {selectedMeta?.initials ?? selected.value.slice(0, 2).toUpperCase()}
              </span>
            )}
          </div>

          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-white">
              {selectedMeta?.name ?? selected.label}
            </p>

            <div className="mt-1 flex items-center gap-2">
              <span className="truncate text-xs text-zinc-400">
                {selectedMeta?.team ?? "Unknown team"}
              </span>

              {selectedMeta?.flagImage ? (
                <div
                  className="flex h-5 w-5 items-center justify-center rounded-full border bg-white/[0.03]"
                  style={{
                    borderColor: selectedMeta?.color ?? "rgba(255,255,255,0.12)",
                  }}
                >
                  <div className="relative h-3.5 w-3.5 overflow-hidden rounded-full">
                    <Image
                      src={selectedMeta.flagImage}
                      alt={selectedMeta.country ?? selectedMeta.name ?? selected.value}
                      fill
                      sizes="14px"
                      className="object-cover"
                    />
                  </div>
                </div>
              ) : null}
            </div>
          </div>
        </div>

        <ChevronDown
          size={18}
          className={`shrink-0 text-zinc-400 transition ${open ? "rotate-180" : ""}`}
        />
      </button>

      {open ? (
        <div className="absolute z-50 mt-2 max-h-80 w-full overflow-y-auto rounded-2xl border border-white/10 bg-[#090b12] p-2 shadow-2xl">
          {options.map((option) => {
            const meta = getDriverMeta(option.value);
            const isSelected = option.value === value;

            return (
              <Link
                key={option.value}
                href={buildHref(option.value)}
                className={`flex items-center justify-between rounded-xl px-3 py-3 transition ${
                  isSelected ? "bg-white/[0.08]" : "hover:bg-white/[0.05]"
                }`}
              >
                <div className="flex min-w-0 items-center gap-3">
                  <div
                    className="flex h-11 w-11 items-center justify-center rounded-full border bg-white/[0.03]"
                    style={{
                      borderColor: meta?.color ?? "rgba(255,255,255,0.12)",
                    }}
                  >
                    {meta?.image ? (
                      <div className="relative h-9 w-9 overflow-hidden rounded-full">
                        <Image
                          src={meta.image}
                          alt={meta.name ?? option.value}
                          fill
                          sizes="36px"
                          className="object-cover"
                        />
                      </div>
                    ) : (
                      <span className="text-xs font-semibold text-white">
                        {meta?.initials ?? option.value.slice(0, 2).toUpperCase()}
                      </span>
                    )}
                  </div>

                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-white">
                      {meta?.name ?? option.label}
                    </p>

                    <div className="mt-1 flex items-center gap-2">
                      <span className="truncate text-xs text-zinc-400">
                        {meta?.team ?? "Unknown team"}
                      </span>

                      {meta?.flagImage ? (
                        <div
                          className="flex h-5 w-5 items-center justify-center rounded-full border bg-white/[0.03]"
                          style={{
                            borderColor: meta?.color ?? "rgba(255,255,255,0.12)",
                          }}
                        >
                          <div className="relative h-3.5 w-3.5 overflow-hidden rounded-full">
                            <Image
                              src={meta.flagImage}
                              alt={meta.country ?? meta.name ?? option.value}
                              fill
                              sizes="14px"
                              className="object-cover"
                            />
                          </div>
                        </div>
                      ) : null}
                    </div>
                  </div>
                </div>

                <div
                  className="ml-3 flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-xs font-semibold text-black"
                  style={{ backgroundColor: meta?.color ?? "#ffffff" }}
                >
                  {meta?.initials ?? option.value.slice(0, 2).toUpperCase()}
                </div>
              </Link>
            );
          })}
        </div>
      ) : null}
    </div>
  );
}