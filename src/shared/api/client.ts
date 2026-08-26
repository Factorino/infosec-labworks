import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";
import toast from "react-hot-toast";
import { APP, SESSION_HEADER } from "@/shared/config";
import type { ApiErrorResponse } from "@/shared/types";
import {
  clearSessionId,
  getSessionId,
  notifyUnauthorized,
} from "@/shared/api/session";

export const apiClient = axios.create({
  baseURL: APP.apiBaseUrl,
  headers: { "Content-Type": "application/json" },
});

// Attach the session id to every outgoing request.
apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const id = getSessionId();
  if (id) config.headers.set(SESSION_HEADER, id);
  return config;
});

// Endpoints where a 401/403 is an expected business outcome (bad credentials,
// "password change required") rather than a dead session — those must NOT
// trigger a global logout or a generic toast; the calling feature handles them.
const SILENT_PATHS = [
  "/auth/login",
  "/auth/change-password-with-token",
  "/auth/change-password",
];

function isSilent(url?: string): boolean {
  if (!url) return false;
  return SILENT_PATHS.some((p) => url.includes(p));
}

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorResponse>) => {
    const status = error.response?.status;
    const url = error.config?.url;

    // A dead/invalid session on a protected call -> drop to the login screen.
    if (status === 401 && !isSilent(url)) {
      clearSessionId();
      notifyUnauthorized();
      return Promise.reject(error);
    }

    // Surface everything else (except the silent business cases) as a toast.
    if (!isSilent(url) && status !== 401) {
      toast.error(getErrorMessage(error));
    }

    return Promise.reject(error);
  },
);

/** Extract a human-readable message from any thrown value. */
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    return (
      (error.response?.data as ApiErrorResponse | undefined)?.message ||
      error.message ||
      "Ошибка запроса"
    );
  }
  if (error instanceof Error) return error.message;
  return "Неизвестная ошибка";
}

/** Pull the backend's discriminating `error_type` out of an axios error. */
export function getErrorType(error: unknown): string | null {
  if (axios.isAxiosError(error)) {
    return (
      (error.response?.data as ApiErrorResponse | undefined)?.error_type ?? null
    );
  }
  return null;
}

/** Pull the structured `detail` payload (e.g. the reset token) from an error. */
export function getErrorDetail(error: unknown): Record<string, unknown> {
  if (axios.isAxiosError(error)) {
    return (
      (error.response?.data as ApiErrorResponse | undefined)?.detail ?? {}
    );
  }
  return {};
}
