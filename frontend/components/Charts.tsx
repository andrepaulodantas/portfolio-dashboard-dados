"use client";

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { categoryColor } from "@/lib/colors";
import { brl, brlCompact, formatDate, formatDayMonth, integer } from "@/lib/format";
import type { CategoryPoint, Granularity, PeriodPoint, StorePoint } from "@/lib/types";

type MoneyRow = { revenue?: number; units?: number; tickets?: number };

function moneyTooltip(row: MoneyRow | undefined, title: string) {
  if (!row) return null;
  return (
    <div className="rounded-lg border border-line bg-paper px-3 py-2 text-xs shadow-sm">
      <p className="font-medium text-ink">{title}</p>
      <p className="mt-1 text-forest">{brl.format(row.revenue ?? 0)}</p>
      <p className="text-ink/70">
        {integer.format(row.tickets ?? 0)} cupons · {integer.format(row.units ?? 0)} un.
      </p>
    </div>
  );
}

export function RevenueChart({
  series,
  granularity,
  onGranularity,
}: {
  series: PeriodPoint[];
  granularity: Granularity;
  onGranularity: (value: Granularity) => void;
}) {
  const options: { id: Granularity; label: string }[] = [
    { id: "day", label: "Dia" },
    { id: "week", label: "Semana" },
    { id: "month", label: "Mês" },
  ];

  return (
    <section className="flex h-[320px] w-full min-w-0 flex-col rounded-2xl border border-line bg-paper p-4">
      <div className="mb-2 flex items-start justify-between gap-3">
        <div>
          <h2 className="font-display text-lg text-moss">Receita ao longo do período</h2>
          <p className="text-xs text-ink/60">Líquida, já com desconto</p>
        </div>
        <div className="flex rounded-full border border-line p-0.5" role="group" aria-label="Granularidade">
          {options.map((option) => (
            <button
              key={option.id}
              type="button"
              aria-pressed={granularity === option.id}
              onClick={() => onGranularity(option.id)}
              className={`rounded-full px-3 py-1 text-xs ${
                granularity === option.id ? "bg-moss text-cream" : "text-ink/70 hover:text-ink"
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>
      {series.length === 0 ? (
        <p className="m-auto text-sm text-ink/60">Sem vendas neste recorte.</p>
      ) : (
        <div className="relative min-h-0 w-full flex-1">
          <div className="absolute inset-0">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={series} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="receita" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#1f6b4a" stopOpacity={0.38} />
                  <stop offset="100%" stopColor="#1f6b4a" stopOpacity={0.04} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="#efe4d2" vertical={false} />
              <XAxis
                dataKey="period"
                tickFormatter={formatDayMonth}
                minTickGap={48}
                interval="equidistantPreserveStart"
                tick={{ fill: "#5e675f", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tickFormatter={(value: number) => brlCompact.format(value)}
                tick={{ fill: "#5e675f", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
                width={72}
              />
              <Tooltip
                content={({ active, payload }) => {
                  if (!active || !payload?.length) return null;
                  const row = payload[0].payload as PeriodPoint;
                  return moneyTooltip(row, formatDate(row.period));
                }}
              />
              <Area
                type="monotone"
                dataKey="revenue"
                stroke="#1f6b4a"
                strokeWidth={2.5}
                fill="url(#receita)"
                fillOpacity={1}
                isAnimationActive={false}
              />
            </AreaChart>
          </ResponsiveContainer>
          </div>
        </div>
      )}
    </section>
  );
}

export function CategoryChart({ categories }: { categories: CategoryPoint[] }) {
  return (
    <section className="flex h-[320px] w-full min-w-0 flex-col rounded-2xl border border-line bg-paper p-4">
      <h2 className="font-display text-lg text-moss">Por categoria</h2>
      <p className="mb-2 text-xs text-ink/60">Receita líquida</p>
      {categories.length === 0 ? (
        <p className="m-auto text-sm text-ink/60">Sem vendas neste recorte.</p>
      ) : (
        <div className="relative min-h-0 w-full flex-1">
          <div className="absolute inset-0">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={categories}
              layout="vertical"
              margin={{ top: 4, right: 12, left: 4, bottom: 0 }}
            >
              <CartesianGrid stroke="#efe4d2" horizontal={false} />
              <XAxis
                type="number"
                tickFormatter={(value: number) => brlCompact.format(value)}
                tick={{ fill: "#5e675f", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                type="category"
                dataKey="category"
                width={92}
                tick={{ fill: "#1a2822", fontSize: 12 }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                content={({ active, payload }) => {
                  if (!active || !payload?.length) return null;
                  const row = payload[0].payload as CategoryPoint;
                  return moneyTooltip(row, row.category);
                }}
              />
              <Bar dataKey="revenue" radius={[0, 5, 5, 0]} isAnimationActive={false}>
                {categories.map((item) => (
                  <Cell key={item.category} fill={categoryColor(item.category)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          </div>
        </div>
      )}
    </section>
  );
}

export function StoreChart({ stores }: { stores: StorePoint[] }) {
  return (
    <section className="flex h-full min-h-[360px] flex-col rounded-2xl border border-line bg-paper p-4">
      <h2 className="font-display text-lg text-moss">Por loja</h2>
      <p className="mb-2 text-xs text-ink/60">Receita líquida no recorte</p>
      {stores.length === 0 ? (
        <p className="m-auto text-sm text-ink/60">Sem vendas neste recorte.</p>
      ) : (
        <div className="relative min-h-0 w-full flex-1">
          <div className="absolute inset-0">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={stores}
              layout="vertical"
              margin={{ top: 4, right: 12, left: 0, bottom: 0 }}
            >
              <CartesianGrid stroke="#efe4d2" horizontal={false} />
              <XAxis
                type="number"
                tickFormatter={(value: number) => brlCompact.format(value)}
                tick={{ fill: "#5e675f", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                type="category"
                dataKey="short_name"
                width={108}
                tick={{ fill: "#1a2822", fontSize: 12 }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                content={({ active, payload }) => {
                  if (!active || !payload?.length) return null;
                  const row = payload[0].payload as StorePoint;
                  return moneyTooltip(row, `${row.store_name} · ${row.city}`);
                }}
              />
              <Bar dataKey="revenue" fill="#1f6b4a" radius={[0, 5, 5, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
          </div>
        </div>
      )}
    </section>
  );
}
