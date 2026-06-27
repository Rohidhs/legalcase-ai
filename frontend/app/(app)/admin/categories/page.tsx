"use client";

import { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import {
  listAdminCategories,
  createAdminCategory,
  deleteAdminCategory,
  createAdminSubcategory,
  deleteAdminSubcategory,
} from "@/services/admin";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { Category } from "@/types";

export default function AdminCategoriesPage() {
  const [categories, setCategories] = useState<Category[] | null>(null);
  const [newCategoryName, setNewCategoryName] = useState("");
  const [newSubName, setNewSubName] = useState<Record<number, string>>({});

  async function refresh() {
    setCategories(await listAdminCategories());
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleAddCategory() {
    const trimmed = newCategoryName.trim();
    if (!trimmed) return;
    await createAdminCategory(trimmed);
    setNewCategoryName("");
    await refresh();
  }

  async function handleDeleteCategory(id: number) {
    if (!confirm("Delete this category? Cases using it will become unclassified.")) return;
    await deleteAdminCategory(id);
    await refresh();
  }

  async function handleAddSubcategory(categoryId: number) {
    const name = (newSubName[categoryId] ?? "").trim();
    if (!name) return;
    await createAdminSubcategory(categoryId, name);
    setNewSubName((prev) => ({ ...prev, [categoryId]: "" }));
    await refresh();
  }

  async function handleDeleteSubcategory(subId: number) {
    await deleteAdminSubcategory(subId);
    await refresh();
  }

  if (!categories) {
    return <Skeleton className="h-96" />;
  }

  return (
    <div className="space-y-6">
      <div className="flex gap-2">
        <Input
          value={newCategoryName}
          onChange={(e) => setNewCategoryName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAddCategory()}
          placeholder="New category name…"
        />
        <Button onClick={handleAddCategory} disabled={!newCategoryName.trim()}>
          <Plus className="h-4 w-4" /> Add category
        </Button>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {categories.map((category) => (
          <Card key={category.id}>
            <div className="flex items-center justify-between">
              <h3 className="font-display text-base font-semibold text-ink">{category.name}</h3>
              <button
                onClick={() => handleDeleteCategory(category.id)}
                className="text-slate-light hover:text-danger"
                aria-label={`Delete ${category.name}`}
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>

            <ul className="mt-3 space-y-1.5">
              {category.subcategories.map((sub) => (
                <li key={sub.id} className="flex items-center justify-between text-sm">
                  <span className="text-ink/80">{sub.name}</span>
                  <button
                    onClick={() => handleDeleteSubcategory(sub.id)}
                    className="text-slate-light hover:text-danger"
                    aria-label={`Delete ${sub.name}`}
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </li>
              ))}
              {category.subcategories.length === 0 && (
                <li className="text-sm text-slate-light">No subcategories yet.</li>
              )}
            </ul>

            <div className="mt-3 flex gap-2">
              <Input
                value={newSubName[category.id] ?? ""}
                onChange={(e) => setNewSubName((prev) => ({ ...prev, [category.id]: e.target.value }))}
                onKeyDown={(e) => e.key === "Enter" && handleAddSubcategory(category.id)}
                placeholder="New subcategory…"
                className="h-8 text-sm"
              />
              <Button size="sm" variant="secondary" onClick={() => handleAddSubcategory(category.id)}>
                Add
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
