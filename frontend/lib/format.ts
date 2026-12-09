export const brl = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
});

export const brlCompact = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  notation: "compact",
  maximumFractionDigits: 1,
});

export const integer = new Intl.NumberFormat("pt-BR", {
  maximumFractionDigits: 0,
});

export const quantity = new Intl.NumberFormat("pt-BR", {
  maximumFractionDigits: 1,
});

export function formatDate(iso: string): string {
  const [year, month, day] = iso.slice(0, 10).split("-");
  if (!year || !month || !day) return iso;
  return `${day}/${month}/${year}`;
}

export function formatDayMonth(iso: string): string {
  const [, month, day] = iso.slice(0, 10).split("-");
  if (!month || !day) return iso;
  return `${day}/${month}`;
}
