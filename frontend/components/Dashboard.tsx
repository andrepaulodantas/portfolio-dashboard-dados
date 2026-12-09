"use client";

import { useEffect, useState } from "react";

import { CategoryChart, RevenueChart, StoreChart } from "@/components/Charts";
import { SalesTable } from "@/components/SalesTable";
import { fetchBundle, fetchMeta, isAbort, type Bundle } from "@/lib/api";
import { brl, formatDate, integer, quantity } from "@/lib/format";
import type { Filters, Granularity, Kpis, Meta } from "@/lib/types";

function Mark() {
  return (
    <svg width="36" height="36" viewBox="0 0 32 32" aria-hidden>
      <rect width="32" height="32" rx="9" fill="#e7b34a" />
      <path d="M6 21c4.2-8 15.8-8 20 0" stroke="#14352b" strokeWidth="2" fill="none" />
      <circle cx="16" cy="12" r="2.5" fill="#14352b" />
    </svg>
  );
}

function Kpi({
  label,
  value,
  hint,
  inverse,
  testId,
}: {
  label: string;
  value: string;
  hint?: string;
  inverse?: boolean;
  testId?: string;
}) {
  return (
    <article
      data-testid={testId}
      className={`rounded-2xl border px-4 py-3 ${
        inverse ? "border-moss bg-moss text-cream" : "border-line bg-paper text-ink"
      }`}
    >
      <p className={`text-xs uppercase tracking-[0.14em] ${inverse ? "text-[#e7d3a4]" : "text-brass"}`}>
        {label}
      </p>
      <p className="mt-1 font-display text-[1.65rem] leading-none tabular-nums">{value}</p>
      {hint ? <p className={`mt-2 text-xs ${inverse ? "text-[#e7d3a4]" : "text-ink/55"}`}>{hint}</p> : null}
    </article>
  );
}

const fieldClass =
  "w-full rounded-lg border border-transparent bg-cream px-2 py-1.5 text-sm text-ink outline-none focus:ring-2 focus:ring-[#e7b34a]";

export function Dashboard() {
  const [meta, setMeta] = useState<Meta | null>(null);
  const [filters, setFilters] = useState<Filters | null>(null);
  const [bundle, setBundle] = useState<Bundle | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    fetchMeta(controller.signal)
      .then((next) => {
        setMeta(next);
        setFilters({
          start: next.min_date,
          end: next.max_date,
          category: "",
          storeId: "",
          granularity: "week",
        });
      })
      .catch((reason: unknown) => {
        if (!isAbort(reason)) {
          setLoading(false);
          setError(reason instanceof Error ? reason.message : "Não foi possível ler a API.");
        }
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!filters) return;
    const controller = new AbortController();
    setLoading(true);
    fetchBundle(filters, controller.signal)
      .then((next) => {
        setBundle(next);
        setError(null);
        setLoading(false);
      })
      .catch((reason: unknown) => {
        if (!isAbort(reason)) {
          setLoading(false);
          setError(reason instanceof Error ? reason.message : "Não foi possível ler a API.");
        }
      });
    return () => controller.abort();
  }, [filters]);

  function patch(partial: Partial<Filters>) {
    setFilters((current) => {
      if (!current) return current;
      const next = { ...current, ...partial };
      if (next.start > next.end) {
        if (partial.start) next.end = next.start;
        else next.start = next.end;
      }
      return next;
    });
  }

  const kpis: Kpis | null = bundle?.kpis ?? null;

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[272px_1fr]">
      <aside className="bg-moss text-cream lg:sticky lg:top-0 lg:flex lg:min-h-screen lg:flex-col">
        <div className="flex flex-1 flex-col gap-5 p-5">
          <div className="flex items-center gap-3">
            <Mark />
            <div>
              <p className="font-display text-xl leading-none">Aurora</p>
              <p className="mt-1 text-xs tracking-[0.16em] text-[#e7d3a4]">MERCADINHO</p>
            </div>
          </div>

          <form className="space-y-4" onSubmit={(event) => event.preventDefault()}>
            <p className="text-xs uppercase tracking-[0.16em] text-[#e7d3a4]">Recorte</p>
            <label className="block text-sm">
              <span className="mb-1 block text-cream/70">De</span>
              <input
                className={fieldClass}
                type="date"
                value={filters?.start ?? ""}
                min={meta?.min_date}
                max={meta?.max_date}
                onChange={(event) => patch({ start: event.target.value })}
                disabled={!filters}
              />
            </label>
            <label className="block text-sm">
              <span className="mb-1 block text-cream/70">Até</span>
              <input
                className={fieldClass}
                type="date"
                value={filters?.end ?? ""}
                min={meta?.min_date}
                max={meta?.max_date}
                onChange={(event) => patch({ end: event.target.value })}
                disabled={!filters}
              />
            </label>
            <label className="block text-sm">
              <span className="mb-1 block text-cream/70">Categoria</span>
              <select
                className={fieldClass}
                value={filters?.category ?? ""}
                onChange={(event) => patch({ category: event.target.value })}
                disabled={!filters}
              >
                <option value="">Todas</option>
                {meta?.categories.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-sm">
              <span className="mb-1 block text-cream/70">Loja</span>
              <select
                className={fieldClass}
                value={filters?.storeId ?? ""}
                onChange={(event) => patch({ storeId: event.target.value })}
                disabled={!filters}
              >
                <option value="">Toda a rede</option>
                {meta?.stores.map((store) => (
                  <option key={store.store_id} value={store.store_id}>
                    {store.short_name} · {store.city}
                  </option>
                ))}
              </select>
            </label>
          </form>

          <div className="mt-8 space-y-2 text-sm text-cream/75">
            <p>
              {meta
                ? `${meta.stores.length} lojas · ${integer.format(meta.products)} produtos`
                : "Carregando o cadastro"}
            </p>
            <p>
              {meta
                ? `${formatDate(meta.min_date)} a ${formatDate(meta.max_date)}`
                : "Série diária"}
            </p>
            <p>{meta ? `${integer.format(meta.rows)} linhas no fato` : ""}</p>
            <p className="pt-2 text-xs leading-relaxed text-cream/55">
              Série sintética gravada no DuckDB deste computador.
            </p>
          </div>
        </div>
      </aside>

      <main className="px-5 py-5 lg:px-7" aria-busy={loading}>
        <header className="mb-4 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="text-xs uppercase tracking-[0.18em] text-brass">Painel de vendas</p>
            <h1 className="font-display text-3xl text-moss">A rede no período</h1>
          </div>
          <p className="text-sm text-ink/70">
            {filters ? `${formatDate(filters.start)} — ${formatDate(filters.end)}` : "…"}
            {loading && bundle ? " · atualizando" : ""}
          </p>
        </header>

        {error ? (
          <div className="mb-4 rounded-2xl border border-[#e2b4a0] bg-[#fff6f1] px-4 py-3 text-sm text-[#6d2e1b]">
            {error} Confira se a API está em http://127.0.0.1:8000.
          </div>
        ) : null}

        <div
          className={`space-y-4 ${loading && bundle ? "opacity-70" : ""}`}
          data-testid={bundle ? "dashboard-ready" : "dashboard-loading"}
        >
          <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <Kpi
              testId="kpi-revenue"
              inverse
              label="Receita líquida"
              value={kpis ? brl.format(kpis.revenue) : "—"}
              hint={kpis ? `Descontos ${brl.format(kpis.discount)}` : undefined}
            />
            <Kpi label="Cupons" value={kpis ? integer.format(kpis.tickets) : "—"} hint="Vendas distintas" />
            <Kpi
              label="Ticket médio"
              value={kpis ? brl.format(kpis.avg_ticket) : "—"}
              hint="Receita ÷ cupons"
            />
            <Kpi label="Unidades" value={kpis ? quantity.format(kpis.units) : "—"} hint="Itens e quilos" />
          </section>

          <section className="grid gap-4 xl:grid-cols-5">
            <div className="min-w-0 xl:col-span-3">
              <RevenueChart
                series={bundle?.series ?? []}
                granularity={filters?.granularity ?? "day"}
                onGranularity={(value: Granularity) => patch({ granularity: value })}
              />
            </div>
            <div className="min-w-0 xl:col-span-2">
              <CategoryChart categories={bundle?.categories ?? []} />
            </div>
          </section>

          <section className="grid gap-4 xl:grid-cols-2">
            <StoreChart stores={bundle?.stores ?? []} />
            <SalesTable products={bundle?.products ?? []} />
          </section>
        </div>
      </main>
    </div>
  );
}
