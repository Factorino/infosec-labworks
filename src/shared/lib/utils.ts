import { formatDistanceToNow, format } from "date-fns";
import { ru } from "date-fns/locale";

export { clsx as cx } from "clsx";

/** Absolute date-time, e.g. "27.05.2026, 20:05". */
export function formatDateTime(value: string | null | undefined): string {
  if (!value) return "—";
  try {
    return format(new Date(value), "dd.MM.yyyy, HH:mm", { locale: ru });
  } catch {
    return String(value);
  }
}

/** Date only, e.g. "27.05.2026". */
export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  try {
    return format(new Date(value), "dd.MM.yyyy", { locale: ru });
  } catch {
    return String(value);
  }
}

/** Relative time, e.g. "2 часа назад". */
export function formatRelative(value: string | null | undefined): string {
  if (!value) return "—";
  try {
    return formatDistanceToNow(new Date(value), {
      addSuffix: true,
      locale: ru,
    });
  } catch {
    return String(value);
  }
}

/** Best-effort friendly device label derived from the user agent. */
export function detectDeviceName(): string {
  const ua = navigator.userAgent;
  const os =
    /Windows/.test(ua) ? "Windows"
    : /Mac OS X|Macintosh/.test(ua) ? "macOS"
    : /Android/.test(ua) ? "Android"
    : /iPhone|iPad|iPod/.test(ua) ? "iOS"
    : /Linux/.test(ua) ? "Linux"
    : "ОС";
  const browser =
    /Edg\//.test(ua) ? "Edge"
    : /OPR\/|Opera/.test(ua) ? "Opera"
    : /Firefox\//.test(ua) ? "Firefox"
    : /Chrome\//.test(ua) ? "Chrome"
    : /Safari\//.test(ua) ? "Safari"
    : "Браузер";
  return `${browser} · ${os}`;
}

/** Number of months until a password expires (negative => already expired). */
export function monthsUntilExpiry(
  changedAt: string | null,
  expiresMonths: number,
): number | null {
  if (expiresMonths <= 0) return null; // bessrochnyy
  if (!changedAt) return -1;
  const changed = new Date(changedAt);
  const expiry = new Date(changed);
  expiry.setMonth(expiry.getMonth() + expiresMonths);
  const now = new Date();
  const diffMs = expiry.getTime() - now.getTime();
  return Math.round(diffMs / (1000 * 60 * 60 * 24 * 30));
}
