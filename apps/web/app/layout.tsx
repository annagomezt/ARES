import type { Metadata } from "next";
import "./globals.css";
import { AppHeader } from "@/components/layout/AppHeader";
import { AppFooter } from "@/components/layout/AppFooter";

export const metadata: Metadata = {
  title: "ARES V6",
  description: "Autonomous Racing Engineering System",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-[#0b0d14] text-white antialiased">
        <div className="relative">
          <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
            <div className="absolute left-[-10%] top-[-120px] h-[380px] w-[380px] rounded-full bg-orange-500/10 blur-[120px]" />
            <div className="absolute right-[-8%] top-[40px] h-[320px] w-[320px] rounded-full bg-sky-500/10 blur-[140px]" />
            <div className="absolute left-[18%] top-[420px] h-[220px] w-[220px] rounded-full bg-orange-400/5 blur-[110px]" />
            <div className="absolute bottom-[-120px] right-[12%] h-[280px] w-[280px] rounded-full bg-violet-500/5 blur-[140px]" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.04),transparent_34%)]" />
          </div>

          <AppHeader />
          {children}
          <AppFooter />
        </div>
      </body>
    </html>
  );
}