export type StoreMeta = {
  store_id: number;
  store_name: string;
  short_name: string;
  city: string;
  state: string;
};

export type Meta = {
  min_date: string;
  max_date: string;
  categories: string[];
  stores: StoreMeta[];
  products: number;
  rows: number;
};

export type Kpis = {
  revenue: number;
  tickets: number;
  avg_ticket: number;
  units: number;
  discount: number;
};

export type PeriodPoint = {
  period: string;
  revenue: number;
  units: number;
  tickets: number;
};

export type CategoryPoint = {
  category: string;
  revenue: number;
  units: number;
  tickets: number;
};

export type StorePoint = {
  store_id: number;
  store_name: string;
  short_name: string;
  city: string;
  state: string;
  revenue: number;
  units: number;
  tickets: number;
};

export type ProductPoint = {
  product_id: number;
  product_name: string;
  category: string;
  revenue: number;
  units: number;
  tickets: number;
};

export type Granularity = "day" | "week" | "month";

export type Filters = {
  start: string;
  end: string;
  category: string;
  storeId: string;
  granularity: Granularity;
};
