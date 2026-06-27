"use client";

import { useEffect, useState } from "react";
import { listAdminUsers, updateAdminUser } from "@/services/admin";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import type { AdminUser } from "@/types";

export default function AdminUsersPage() {
  const [users, setUsers] = useState<AdminUser[] | null>(null);

  async function refresh() {
    setUsers(await listAdminUsers());
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleToggleActive(user: AdminUser) {
    await updateAdminUser(user.id, { is_active: !user.is_active });
    await refresh();
  }

  if (!users) {
    return <Skeleton className="h-96" />;
  }

  return (
    <Card className="overflow-x-auto p-0">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-line text-left text-xs uppercase tracking-wide text-slate-light">
            <th className="px-5 py-3 font-medium">Email</th>
            <th className="px-5 py-3 font-medium">Name</th>
            <th className="px-5 py-3 font-medium">Role</th>
            <th className="px-5 py-3 font-medium">Status</th>
            <th className="px-5 py-3 font-medium">Joined</th>
            <th className="px-5 py-3 font-medium"></th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {users.map((user) => (
            <tr key={user.id}>
              <td className="px-5 py-3 text-ink">{user.email}</td>
              <td className="px-5 py-3 text-slate">{user.full_name ?? "—"}</td>
              <td className="px-5 py-3">
                <Badge tone={user.role === "admin" ? "warning" : "neutral"}>{user.role}</Badge>
              </td>
              <td className="px-5 py-3">
                <Badge tone={user.is_active ? "success" : "danger"}>
                  {user.is_active ? "Active" : "Deactivated"}
                </Badge>
              </td>
              <td className="px-5 py-3 font-mono text-xs text-slate-light">
                {new Date(user.created_at).toLocaleDateString()}
              </td>
              <td className="px-5 py-3 text-right">
                <button
                  onClick={() => handleToggleActive(user)}
                  className="text-xs font-medium text-slate hover:text-ink"
                >
                  {user.is_active ? "Deactivate" : "Reactivate"}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}
