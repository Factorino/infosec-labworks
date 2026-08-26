import { Navigate } from "react-router-dom";
import { Spinner } from "@/shared/ui";
import { useAuthBootstrap, useAuthStore } from "@/entities/auth/controller";
import { isAdmin } from "@/entities/user/lib";

/**
 * Blocks rendering of the route tree until the one-shot bootstrap (hydrating
 * the user from a persisted session) has finished — prevents a login flash on
 * reload.
 */
export function AuthGate({ children }: { children: React.ReactNode }) {
  const initialized = useAuthBootstrap();
  if (!initialized) {
    return (
      <div className="min-h-screen flex items-center justify-center auth-backdrop">
        <Spinner className="w-8 h-8" />
      </div>
    );
  }
  return <>{children}</>;
}

export function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export function AdminRoute({ children }: { children: React.ReactNode }) {
  const user = useAuthStore((s) => s.user);
  if (!isAdmin(user)) return <Navigate to="/" replace />;
  return <>{children}</>;
}

export function PublicRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (isAuthenticated) return <Navigate to="/" replace />;
  return <>{children}</>;
}
