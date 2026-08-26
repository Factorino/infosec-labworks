import { Navigate, Route, Routes } from "react-router-dom";
import {
  AdminRoute,
  AuthGate,
  ProtectedRoute,
  PublicRoute,
} from "@/app/router/guards";
import { AppLayout } from "@/widgets/app-layout/AppLayout";
import { LoginPage } from "@/pages/login/LoginPage";
import { SetPasswordPage } from "@/pages/set-password/SetPasswordPage";
import { AccountPage } from "@/pages/account/AccountPage";
import { UsersPage } from "@/pages/users/UsersPage";
import { NotFoundPage } from "@/pages/not-found/NotFoundPage";

export function App() {
  return (
    <AuthGate>
      <Routes>
        <Route
          path="/login"
          element={
            <PublicRoute>
              <LoginPage />
            </PublicRoute>
          }
        />
        {/* Reachable even when partly-authenticated (token reset flow). */}
        <Route path="/set-password" element={<SetPasswordPage />} />

        <Route
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<AccountPage />} />
          <Route
            path="users"
            element={
              <AdminRoute>
                <UsersPage />
              </AdminRoute>
            }
          />
        </Route>

        <Route path="/404" element={<NotFoundPage />} />
        <Route path="*" element={<Navigate to="/404" replace />} />
      </Routes>
    </AuthGate>
  );
}
