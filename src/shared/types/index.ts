// ─────────────────────────────────────────────────────────────────────────────
// Cross-cutting transport types shared by every entity client.
// These mirror the backend's generic query DTOs (filter / sort / pagination)
// and the unified error envelope produced by the API error handler.
// ─────────────────────────────────────────────────────────────────────────────

// ── API error envelope (presentation/api/handlers/error.py) ──
export interface ApiErrorResponse {
  status_code: number;
  error_type: string;
  message: string;
  detail?: Record<string, unknown>;
}

// ── Filtering ──
export type OperatorScalar = "eq" | "ne" | "gt" | "ge" | "lt" | "le";
export type OperatorStr = "like" | "ilike";
export type OperatorList = "in" | "not_in";
export type OperatorNull = "is_null" | "is_not_null";
export type FilterOperator =
  | OperatorScalar
  | OperatorStr
  | OperatorList
  | OperatorNull;

export interface FilterParam {
  field: string;
  operator: FilterOperator;
  value?: string | number | boolean | Array<string | number | boolean> | null;
}

export interface FilterDto {
  params: FilterParam[];
}

// ── Sorting ──
export type SortDirection = "asc" | "desc";

export interface SortParam {
  field: string;
  direction: SortDirection;
}

export interface SortDto {
  params: SortParam[];
}

// ── Pagination ──
export interface PaginationDto {
  page: number;
  page_size: number;
}

export interface PageMeta {
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface Page<T> {
  data: T[];
  meta: PageMeta;
}

export interface SearchRequest {
  filter?: FilterDto | null;
  sort?: SortDto | null;
  pagination?: PaginationDto;
}
