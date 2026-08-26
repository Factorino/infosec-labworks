import { Navigate, useSearchParams } from "react-router-dom";
import { KeyRound } from "lucide-react";
import { APP } from "@/shared/config";
import { ThemeToggle } from "@/widgets/theme-toggle/ThemeToggle";
import { SetPasswordForm } from "@/features/auth/set-password/SetPasswordForm";

export function SetPasswordPage() {
  const [params] = useSearchParams();
  const token = params.get("token");
  const firstLogin = params.get("first") === "1";

  if (!token) return <Navigate to="/login" replace />;

  return (
    <div className="min-h-screen flex items-center justify-center p-4 auth-backdrop relative">
      <div className="absolute inset-0 bg-grid [background-size:32px_32px] opacity-40 pointer-events-none" />
      <div className="absolute top-4 right-4 z-10">
        <ThemeToggle />
      </div>

      <div className="w-full max-w-md relative z-10">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-brand-600 text-white mb-4 shadow-glow">
            <KeyRound className="w-8 h-8" />
          </div>
          <h1 className="text-2xl font-display font-bold tracking-tight">
            {firstLogin ? "Задайте пароль" : "Новый пароль"}
          </h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">
            {firstLogin
              ? "Это первый вход — установите постоянный пароль."
              : "Срок действия пароля истёк — задайте новый."}
          </p>
        </div>

        <div className="card p-8 shadow-xl">
          <SetPasswordForm token={token} firstLogin={firstLogin} />
        </div>

        <p className="mt-6 text-center text-xs text-slate-400">{APP.fullName}</p>
      </div>
    </div>
  );
}
