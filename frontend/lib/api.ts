import type {
  CategoryPoint,
  Filters,
  Kpis,
  Meta,
  PeriodPoint,
  ProductPoint,
  StorePoint,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export function isAbort(error: unknown): boolean {
  return error instanceof DOMException && error.name === "AbortError";
}

async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`${BASE}${path}`, { signal, cache: "no-store" });
  if (!response.ok) {
    let detail = `Erro ${response.status}`;
    try {
      const body: unknown = await response.json();
      if (
        body &&
        typeof body === "object" &&
        "detail" in body &&
        typeof body.detail === "string"
      ) {
        detail = body.detail;
      }
    } catch {
      detail = response.statusText || detail;
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export function queryString(filters: Filters): string {
  const params = new URLSearchParams();
  params.set("start", filters.start);
  params.set("end", filters.end);
  if (filters.category) params.set("category", filters.category);
  if (filters.storeId) params.set("store_id", filters.storeId);
  return params.toString();
}

export function fetchMeta(signal?: AbortSignal): Promise<Meta> {
  return getJson<Meta>("/api/meta", signal);
}

export type Bundle = {
  kpis: Kpis;
  series: PeriodPoint[];
  categories: CategoryPoint[];
  stores: StorePoint[];
  products: ProductPoint[];
};

export async function fetchBundle(filters: Filters, signal?: AbortSignal): Promise<Bundle> {
  const query = queryString(filters);
  const [kpis, series, categories, stores, products] = await Promise.all([
    getJson<Kpis>(`/api/kpis?${query}`, signal),
    getJson<PeriodPoint[]>(
      `/api/sales/by-period?${query}&granularity=${filters.granularity}`,
      signal,
    ),
    getJson<CategoryPoint[]>(`/api/sales/by-category?${query}`, signal),
    getJson<StorePoint[]>(`/api/sales/by-store?${query}`, signal),
    getJson<ProductPoint[]>(`/api/products/top?${query}&limit=8`, signal),
  ]);
  return { kpis, series, categories, stores, products };
}
