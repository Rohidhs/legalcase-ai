"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, FolderClosed, Plus, LogOut, Scale, ShieldCheck, Menu, X } from "lucide-react";
import { useAuth } from "@/hooks/use-auth";
import { cn } from "@/lib/utils";

const baseNavItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/cases", label: "Cases", icon: FolderClosed },
];

const adminNavItem = { href: "/admin", label: "Admin", icon: ShieldCheck };

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAuth();
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const navItems = user?.role === "admin" ? [...baseNavItems, adminNavItem] : baseNavItems;

  return (
    <div className="min-h-screen bg-paper">
      <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-line bg-paper/95 px-6 backdrop-blur">
        <div className="flex items-center gap-3">
          <button
            onClick={() => setMobileNavOpen((open) => !open)}
            className="rounded-md p-1.5 text-slate hover:bg-ink/[0.04] md:hidden"
            aria-label={mobileNavOpen ? "Close menu" : "Open menu"}
          >
            {mobileNavOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
          <Link href="/dashboard" className="flex items-center gap-2 font-display text-lg font-semibold text-ink">
            <Scale className="h-5 w-5 text-seal" strokeWidth={2.25} />
            LegalCase AI
          </Link>
        </div>
        <div className="flex items-center gap-4">
          <span className="hidden font-mono text-xs text-slate sm:inline">{user?.email}</span>
          <button
            onClick={logout}
            className="flex items-center gap-1.5 text-sm text-slate hover:text-ink"
            aria-label="Log out"
          >
            <LogOut className="h-4 w-4" />
            <span className="hidden sm:inline">Log out</span>
          </button>
        </div>
      </header>

      {/* Mobile nav drawer */}
      {mobileNavOpen && (
        <div className="border-b border-line bg-paper px-4 py-3 md:hidden">
          <nav className="space-y-1">
            {navItems.map((item) => {
              const active = pathname === item.href || pathname?.startsWith(item.href + "/");
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setMobileNavOpen(false)}
                  className={cn(
                    "flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                    active ? "bg-ink text-paper" : "text-slate hover:bg-ink/[0.04] hover:text-ink"
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </Link>
              );
            })}
            <Link
              href="/cases/new"
              onClick={() => setMobileNavOpen(false)}
              className="flex items-center gap-2.5 rounded-md bg-seal/10 px-3 py-2 text-sm font-medium text-seal"
            >
              <Plus className="h-4 w-4" />
              New case
            </Link>
          </nav>
        </div>
      )}

      <div className="flex">
        <aside className="sticky top-16 hidden h-[calc(100vh-4rem)] w-56 shrink-0 border-r border-line p-4 md:block">
          <nav className="space-y-1">
            {navItems.map((item) => {
              const active = pathname === item.href || pathname?.startsWith(item.href + "/");
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                    active ? "bg-ink text-paper" : "text-slate hover:bg-ink/[0.04] hover:text-ink"
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <Link href="/cases/new" className="mt-6 block">
            <span className="flex items-center justify-center gap-1.5 rounded-md bg-seal/10 px-3 py-2 text-sm font-medium text-seal hover:bg-seal/15">
              <Plus className="h-4 w-4" />
              New case
            </span>
          </Link>
        </aside>

        <main className="flex-1 px-6 py-8 md:px-10">{children}</main>
      </div>
    </div>
  );
}
