export const CATEGORY_COLORS: Record<string, string> = {
  Mercearia: "#1f6b4a",
  Bebidas: "#d08a1a",
  Hortifruti: "#3d8b5f",
  Limpeza: "#3d6d8c",
  Padaria: "#b8612e",
  Laticínios: "#8a6239",
};

export function categoryColor(category: string): string {
  return CATEGORY_COLORS[category] ?? "#1f6b4a";
}
