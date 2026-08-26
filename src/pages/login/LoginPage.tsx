import { ShieldCheck } from "lucide-react";
import { APP } from "@/shared/config";
import { ThemeToggle } from "@/widgets/theme-toggle/ThemeToggle";
import { LoginForm } from "@/features/auth/login/LoginForm";

export function LoginPage() {
  return (
    <div className="min-h-screen flex items-center justify-center p-4 auth-backdrop relative">
      <div className="absolute inset-0 bg-grid [background-size:32px_32px] opacity-40 pointer-events-none" />
      <div className="absolute top-4 right-4 z-10">
        <ThemeToggle />
      </div>

      <div className="w-full max-w-md relative z-10">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-brand-600 text-white mb-4 shadow-glow">
            <ShieldCheck className="w-8 h-8" />
          </div>
          <h1 className="text-3xl font-display font-bold tracking-tight">
            {APP.name}
          </h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">
            {APP.subtitle}
          </p>
        </div>

        <div className="card p-8 shadow-xl">
          <h2 className="text-xl font-display font-semibold mb-6">
            Вход в систему
          </h2>
          <LoginForm />
        </div>
      </div>
    </div>
  );
}
