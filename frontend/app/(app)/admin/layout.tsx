"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { RequireAdmin } from "@/components/auth/require-admin";
import { cn } from "@/lib/utils";

const subNav = [
  { href: "/admin", label: "Analytics" },
  { href: "/admin/users", label: "Users" },
  { href: "/admin/cases", label: "Cases" },
  { href: "/admin/categories", label: "Categories" },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <RequireAdmin>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-2xl font-semibold text-ink">Admin</h1>
          <p className="mt-1 text-sm text-slate">Users, cases, taxonomy, and platform analytics.</p>
        </div>

        <div className="flex gap-1 overflow-x-auto border-b border-line">
          {subNav.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "relative shrink-0 px-3.5 py-2 text-sm font-medium transition-colors",
                  active ? "text-ink" : "text-slate hover:text-ink"
                )}
              >
                {item.label}
                {active && <span className="absolute inset-x-0 -bottom-px h-[2px] bg-ink" />}
              </Link>
            );
          })}
        </div>

        {children}
      </div>
    </RequireAdmin>
  );
}
