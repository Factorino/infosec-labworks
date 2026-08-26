import { create } from "zustand";
import {
  clearSessionId,
  getSessionId,
  onUnauthorized,
  setSessionId,
} from "@/shared/api";
import type { UserView } from "@/entities/user/dto";

interface AuthState {
  /** Compact current user; null while logged out. */
  user: UserView | null;
  /** false until the initial /users/me bootstrap has resolved one way or another. */
  initialized: boolean;
  isAuthenticated: boolean;

  /** Establish a session after a successful login / token reset. */
  setSession: (sessionId: string, user: UserView) => void;
  /** Refresh the cached user (e.g. after re-fetching /users/me). */
  setUser: (user: UserView) => void;
  /** Drop all auth state locally. */
  clear: () => void;
  markInitialized: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  initialized: false,
  isAuthenticated: false,

  setSession: (sessionId, user) => {
    setSessionId(sessionId);
    set({ user, isAuthenticated: true, initialized: true });
  },
  setUser: (user) => set({ user, isAuthenticated: true }),
  clear: () => {
    clearSessionId();
    set({ user: null, isAuthenticated: false, initialized: true });
  },
  markInitialized: () => set({ initialized: true }),
}));

// When the API reports the session is dead, drop the user so guards redirect.
onUnauthorized(() => {
  useAuthStore.getState().clear();
});

/** True if a session id is persisted but we haven't yet hydrated the user. */
export function hasPersistedSession(): boolean {
  return !!getSessionId();
}
