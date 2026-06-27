import { apiFetch } from "@/lib/api";
import type { AdminCase, AdminUser, Analytics, Category } from "@/types";

export async function listAdminUsers() {
  return apiFetch<AdminUser[]>("/admin/users");
}

export async function updateAdminUser(userId: string, payload: { is_active?: boolean; role?: "user" | "admin" }) {
  return apiFetch<AdminUser>(`/admin/users/${userId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function listAdminCases() {
  return apiFetch<AdminCase[]>("/admin/cases");
}

export async function listAdminCategories() {
  return apiFetch<Category[]>("/admin/categories");
}

export async function createAdminCategory(name: string) {
  return apiFetch<Category>("/admin/categories", {
    method: "POST",
    body: JSON.stringify({ name }),
  });
}

export async function deleteAdminCategory(categoryId: number) {
  return apiFetch<void>(`/admin/categories/${categoryId}`, { method: "DELETE" });
}

export async function createAdminSubcategory(categoryId: number, name: string) {
  return apiFetch<Category>(`/admin/categories/${categoryId}/subcategories`, {
    method: "POST",
    body: JSON.stringify({ name }),
  });
}

export async function deleteAdminSubcategory(subcategoryId: number) {
  return apiFetch<void>(`/admin/subcategories/${subcategoryId}`, { method: "DELETE" });
}

export async function getAnalytics() {
  return apiFetch<Analytics>("/admin/analytics");
}
