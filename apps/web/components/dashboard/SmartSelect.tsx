"use client";

import Image from "next/image";
import { useEffect, useMemo, useRef, useState } from "react";
import { Check, ChevronDown, Search } from "lucide-react";

type SmartSelectOption = {
  value: string;
  label: string;
  subtitle?: string;
  available?: boolean;
  color?: string;
  image?: string;
  initials?: string;
  flagImage?: string;
};

type SmartSelectProps = {
  label: string;
  value: string;
  options: SmartSelectOption[];
  onChange: (value: string) => void;
  searchable?: boolean;
};

export function SmartSelect({
  label,
  value,
  options,
  onChange,
  searchable = false,
}: SmartSelectProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const rootRef = useRef<HTMLDivElement | null>(null);

  const selected = options.find((option) => option.value === value);

  const filteredOptions = useMemo(() => {
    if (!searchable || !query.trim()) return options;

    const q = query.toLowerCase().trim();
    return options.filter(
      (option) =>
        option.label.toLowerCase().includes(q) ||
        option.subtitle?.toLowerCase().includes(q)
    );
  }, [options, query, searchable]);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (!rootRef.current) return;
      if (!rootRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }

    function handleEscape(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }

    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleEscape);

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleEscape);
    };
  }, []);

  return (
    <div
      ref={rootRef}
      className="rounded-2xl border border-white/10 bg-black/20 p-4"
    >
      <label className="text-xs uppercase tracking-[0.2em] text-zinc-500">
        {label}
      </label>

      <div className="relative mt-3">
        <button
          type="button"
          onClick={() => setOpen((prev) => !prev)}
          className="flex w-full items-center justify-between rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-zinc-200 transition hover:border-white/20"
        >
          <div className="flex min-w-0 items-center gap-3">
            {selected?.image ? (
              <div
                className="relative h-10 w-10 overflow-hidden rounded-full border"
                style={{ borderColor: selected.color ?? "rgba(255,255,255,0.12)" }}
              >
                <Image
                  src={selected.image}
                  alt={selected.label}
                  fill
                  sizes="40px"
                  className="object-cover"
                />
              </div>
            ) : selected?.flagImage ? (
              <div
                className="flex h-10 w-10 items-center justify-center rounded-full border bg-white/[0.03]"
                style={{
                  borderColor: selected.color ?? "rgba(255,255,255,0.12)",
                  boxShadow: selected.color
                    ? `0 0 0 1px ${selected.color}22, 0 0 18px ${selected.color}22`
                    : undefined,
                }}
              >
                <div className="relative h-7 w-7 overflow-hidden rounded-full">
                  <Image
                    src={selected.flagImage}
                    alt={selected.label}
                    fill
                    sizes="28px"
                    className="object-cover"
                  />
                </div>
              </div>
            ) : (
              <div
                className="flex h-10 w-10 items-center justify-center rounded-full border text-[13px] font-semibold tracking-tight text-white"
                style={{
                  borderColor: selected?.color ?? "rgba(255,255,255,0.12)",
                  color: "#fff",
                }}
              >
                <span className="font-orbitron italic">
                  {selected?.initials ?? "YR"}
                </span>
              </div>
            )}

            <div className="min-w-0 text-left">
              <p className="truncate text-sm font-medium text-white">
                {selected?.label ?? "Select option"}
              </p>
              {selected?.subtitle ? (
                <p className="truncate text-xs text-zinc-400">
                  {selected.subtitle}
                </p>
              ) : null}
            </div>
          </div>

          <ChevronDown
            size={16}
            className={`ml-3 shrink-0 text-zinc-400 transition ${
              open ? "rotate-180" : ""
            }`}
          />
        </button>

        {open ? (
          <div className="absolute z-50 mt-2 w-full overflow-hidden rounded-2xl border border-white/10 bg-[#0b0f17] shadow-2xl">
            {searchable ? (
              <div className="border-b border-white/10 p-3">
                <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-black/20 px-3 py-2">
                  <Search size={15} className="text-zinc-500" />
                  <input
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Search..."
                    className="w-full bg-transparent text-sm text-zinc-200 outline-none placeholder:text-zinc-500"
                  />
                </div>
              </div>
            ) : null}

            <div className="max-h-80 overflow-y-auto p-2">
              {filteredOptions.length > 0 ? (
                filteredOptions.map((option) => {
                  const isSelected = option.value === value;

                  return (
                    <button
                      key={option.value}
                      type="button"
                      onClick={() => {
                        onChange(option.value);
                        setOpen(false);
                        setQuery("");
                      }}
                      className={`flex w-full items-center justify-between rounded-xl px-3 py-3 text-left transition ${
                        isSelected
                          ? "bg-orange-500/15"
                          : "hover:bg-white/[0.05]"
                      }`}
                    >
                      <div className="flex min-w-0 items-center gap-3">
                        <div
                          className="h-11 w-1 rounded-full"
                          style={{
                            backgroundColor:
                              option.color ?? "rgba(255,255,255,0.15)",
                          }}
                        />

                        {option.image ? (
                          <div
                            className="relative h-11 w-11 overflow-hidden rounded-full border"
                            style={{
                              borderColor:
                                option.color ?? "rgba(255,255,255,0.12)",
                            }}
                          >
                            <Image
                              src={option.image}
                              alt={option.label}
                              fill
                              sizes="40px"
                              className="object-cover"
                            />
                          </div>
                        ) : option.flagImage ? (
                          <div
                            className="flex h-11 w-11 items-center justify-center rounded-full border bg-white/[0.03]"
                            style={{
                              borderColor: option.color ?? "rgba(255,255,255,0.12)",
                              boxShadow: option.color
                                ? `0 0 0 1px ${option.color}22, 0 0 18px ${option.color}22`
                                : undefined,
                            }}
                          >
                            <div className="relative h-8 w-8 overflow-hidden rounded-full">
                              <Image
                                src={option.flagImage}
                                alt={option.label}
                                fill
                                sizes="32px"
                                className="object-cover"
                              />
                            </div>
                          </div>
                        ) : (
                          <div
                            className="flex h-11 w-11 items-center justify-center rounded-full border text-[14px] font-semibold tracking-tight text-white"
                            style={{
                              borderColor:
                                option.color ?? "rgba(255,255,255,0.12)",
                            }}
                          >
                            <span className="font-orbitron italic">
                              {option.initials ?? "YR"}
                            </span>
                          </div>
                        )}

                        <div className="min-w-0">
                          <p
                            className={`truncate text-sm font-medium ${
                              isSelected ? "text-orange-100" : "text-white"
                            }`}
                          >
                            {option.label}
                          </p>
                          {option.subtitle ? (
                            <p className="truncate text-xs text-zinc-400">
                              {option.subtitle}
                            </p>
                          ) : null}
                        </div>
                      </div>

                      <div className="ml-3 flex shrink-0 items-center gap-2">
                        <span
                          className={`rounded-full px-2.5 py-1 text-[11px] ${
                            option.available === false
                              ? "border border-yellow-500/20 bg-yellow-500/10 text-yellow-300"
                              : "border border-green-500/20 bg-green-500/10 text-green-300"
                          }`}
                        >
                          {option.available === false ? "No run" : "Ready"}
                        </span>

                        {isSelected ? (
                          <Check size={16} className="text-orange-300" />
                        ) : null}
                      </div>
                    </button>
                  );
                })
              ) : (
                <div className="px-3 py-4 text-sm text-zinc-500">
                  No results found.
                </div>
              )}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}