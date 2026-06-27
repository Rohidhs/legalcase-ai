import { apiFetch } from "@/lib/api";
import type { Category } from "@/types";

export async function listCategories() {
  return apiFetch<Category[]>("/categories");
}
