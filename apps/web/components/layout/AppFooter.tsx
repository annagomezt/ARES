export function AppFooter() {
  return (
    <footer className="mt-12 border-t border-white/10 bg-[#0b0d14]">
      <div className="mx-auto flex max-w-7xl flex-col gap-4 px-6 py-8 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm font-medium text-white">ARES V6</p>
          <p className="mt-1 text-sm text-zinc-400">
            Autonomous Racing Engineering System
          </p>
        </div>

        <div className="text-sm text-zinc-400 md:text-right">
          <p>© 2026 Anna Gomez. All rights reserved.</p>
          <p className="mt-1">
            This project, interface and visual structure are proprietary.
          </p>
        </div>
      </div>
    </footer>
  );
}