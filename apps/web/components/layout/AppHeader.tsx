"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { label: "Home", href: "/" },
  { label: "Dashboard", href: "/dashboard" },
  { label: "Compare", href: "/compare" },
  { label: "Race", href: "/race" },
  { label: "Docs", href: "/docs" },
];

function isActive(pathname: string, href: string) {
  if (href === "/") return pathname === "/";
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function AppHeader() {
  const pathname = usePathname();

  return (
    <header className="sticky top-0 z-50 border-b border-white/10 bg-[#0b0d14]/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-6 py-4">
        <Link
          href="/"
          className="group flex items-center gap-3 rounded-full transition"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-2xl border border-orange-500/20 bg-orange-500/10 text-sm font-semibold text-orange-300">
            A6
          </div>

          <div className="min-w-0">
            <p className="text-[11px] uppercase tracking-[0.28em] text-orange-400">
              ARES V6
            </p>
            <p className="text-sm font-medium text-white transition group-hover:text-orange-300">
              Racing interface
            </p>
          </div>
        </Link>

        <nav className="hidden items-center gap-2 md:flex">
          {navItems.map((item) => {
            const active = isActive(pathname, item.href);

            return (
              <Link
                key={item.href}
                href={item.href}
                className={`rounded-full px-4 py-2 text-sm font-medium transition ${
                  active
                    ? "border border-orange-500/20 bg-orange-500/10 text-orange-200"
                    : "border border-transparent text-zinc-300 hover:border-white/10 hover:bg-white/[0.04] hover:text-white"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="hidden md:block">
          <Link
            href="/dashboard"
            className="rounded-full border border-white/10 bg-white/[0.03] px-4 py-2 text-sm font-medium text-zinc-100 transition hover:bg-white/[0.06]"
          >
            Open workspace
          </Link>
        </div>
      </div>
    </header>
  );
}