/**
 * Tiny, dependency-free holder for the current session id.
 *
 * The infosec backend authenticates every protected request via the
 * `X-Session-ID` header rather than cookies, so the id must be persisted on the
 * client and attached to each call. This module is the single source of truth
 * for that id. It lives in `shared` (not in an entity) precisely so the axios
 * client can read it without creating a `shared -> entities` import cycle.
 */

const STORAGE_KEY = "infosec-session-id";

let sessionId: string | null = readInitial();

type Listener = () => void;
const unauthorizedListeners = new Set<Listener>();

function readInitial(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

export function getSessionId(): string | null {
  return sessionId;
}

export function setSessionId(id: string): void {
  sessionId = id;
  try {
    localStorage.setItem(STORAGE_KEY, id);
  } catch {
    /* storage unavailable — keep in memory only */
  }
}

export function clearSessionId(): void {
  sessionId = null;
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    /* noop */
  }
}

/** Register a callback fired when the API reports the session is no longer valid. */
export function onUnauthorized(listener: Listener): () => void {
  unauthorizedListeners.add(listener);
  return () => unauthorizedListeners.delete(listener);
}

export function notifyUnauthorized(): void {
  unauthorizedListeners.forEach((l) => l());
}
