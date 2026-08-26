import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type {
  FilterParam,
  PaginationDto,
  SearchRequest,
  SortDirection,
  SortParam,
} from "@/shared/types";

export function useDebounce<T>(value: T, delay = 350): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(t);
  }, [value, delay]);
  return debounced;
}

export interface UseTableQuery {
  search: string;
  setSearch: (q: string) => void;
  filters: FilterParam[];
  setFilter: (f: FilterParam) => void;
  removeFilter: (field: string) => void;
  sort: SortParam[];
  toggleSort: (field: string) => void;
  pagination: PaginationDto;
  setPage: (page: number) => void;
  setPageSize: (size: number) => void;
  build: (searchField?: string) => SearchRequest;
}

/**
 * Encapsulates the local state of a server-paginated table: free-text search
 * (debounced), structured filters, multi-cycle sorting and pagination — and
 * assembles the backend `SearchRequest` payload from it.
 */
export function useTableQuery(defaultPageSize = 25): UseTableQuery {
  const [search, setSearch] = useState("");
  const debounced = useDebounce(search);
  const [filters, setFilters] = useState<FilterParam[]>([]);
  const [sort, setSort] = useState<SortParam[]>([]);
  const [pagination, setPagination] = useState<PaginationDto>({
    page: 1,
    page_size: defaultPageSize,
  });

  const setFilter = useCallback((f: FilterParam) => {
    setFilters((prev) => [...prev.filter((p) => p.field !== f.field), f]);
    setPagination((p) => ({ ...p, page: 1 }));
  }, []);

  const removeFilter = useCallback((field: string) => {
    setFilters((prev) => prev.filter((p) => p.field !== field));
    setPagination((p) => ({ ...p, page: 1 }));
  }, []);

  const toggleSort = useCallback((field: string) => {
    setSort((prev) => {
      const existing = prev.find((s) => s.field === field);
      if (!existing) return [{ field, direction: "asc" as SortDirection }];
      if (existing.direction === "asc")
        return [{ field, direction: "desc" as SortDirection }];
      return [];
    });
  }, []);

  const setPage = useCallback(
    (page: number) => setPagination((p) => ({ ...p, page })),
    [],
  );
  const setPageSize = useCallback(
    (page_size: number) => setPagination({ page: 1, page_size }),
    [],
  );

  // Reset to page 1 whenever the debounced query changes.
  const prev = useRef(debounced);
  useEffect(() => {
    if (prev.current !== debounced) {
      setPagination((p) => ({ ...p, page: 1 }));
      prev.current = debounced;
    }
  }, [debounced]);

  const build = useCallback(
    (searchField?: string): SearchRequest => {
      const all = [...filters];
      if (debounced && searchField) {
        all.push({
          field: searchField,
          operator: "ilike",
          value: `%${debounced}%`,
        });
      }
      return {
        filter: all.length ? { params: all } : null,
        sort: sort.length ? { params: sort } : null,
        pagination,
      };
    },
    [filters, sort, pagination, debounced],
  );

  return useMemo(
    () => ({
      search,
      setSearch,
      filters,
      setFilter,
      removeFilter,
      sort,
      toggleSort,
      pagination,
      setPage,
      setPageSize,
      build,
    }),
    [
      search,
      filters,
      setFilter,
      removeFilter,
      sort,
      toggleSort,
      pagination,
      setPage,
      setPageSize,
      build,
    ],
  );
}
