import { useEffect, useRef } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { authClient } from "@/entities/auth/client";
import type {
  ChangePasswordRequest,
  ChangePasswordWithTokenRequest,
  LoginRequest,
} from "@/entities/auth/dto";
import { userClient } from "@/entities/user/client";
import {
  hasPersistedSession,
  useAuthStore,
} from "@/entities/auth/controller/auth-store";

export {
  useAuthStore,
  hasPersistedSession,
} from "@/entities/auth/controller/auth-store";

/**
 * One-shot bootstrap: if a session id was persisted from a previous visit, try
 * to hydrate the current user from /users/me. Runs once on app start.
 */
export function useAuthBootstrap(): boolean {
  const initialized = useAuthStore((s) => s.initialized);
  const setUser = useAuthStore((s) => s.setUser);
  const markInitialized = useAuthStore((s) => s.markInitialized);
  const started = useRef(false);

  useEffect(() => {
    if (started.current || initialized) return;
    started.current = true;

    if (!hasPersistedSession()) {
      markInitialized();
      return;
    }
    userClient
      .me()
      .then((user) => setUser(user))
      .catch(() => {
        /* 401 is handled by the interceptor -> clear(); other errors below */
      })
      .finally(() => markInitialized());
  }, [initialized, setUser, markInitialized]);

  return initialized;
}

/** Full current-user view (policy, last change) for the account page. */
export function useCurrentUserFull() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  return useQuery({
    queryKey: ["users", "me"],
    queryFn: () => userClient.me(),
    enabled: isAuthenticated,
  });
}

export function useLogin() {
  return useMutation({
    mutationFn: (request: LoginRequest) => authClient.login(request),
  });
}

export function useLogout() {
  const clear = useAuthStore((s) => s.clear);
  return useMutation({
    mutationFn: () => authClient.logout(),
    // Whatever the server says, the local session is gone afterwards.
    onSettled: () => clear(),
  });
}

export function useChangePassword() {
  return useMutation({
    mutationFn: ({
      userId,
      request,
    }: {
      userId: string;
      request: ChangePasswordRequest;
    }) => authClient.changePassword(userId, request),
  });
}

export function useChangePasswordWithToken() {
  return useMutation({
    mutationFn: (request: ChangePasswordWithTokenRequest) =>
      authClient.changePasswordWithToken(request),
  });
}
