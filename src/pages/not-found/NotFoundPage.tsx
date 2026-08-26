import { Link } from "react-router-dom";
import { Compass } from "lucide-react";

export function NotFoundPage() {
  return (
    <div className="min-h-screen flex items-center justify-center p-4 auth-backdrop">
      <div className="text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-card-light dark:bg-card-dark border border-border-light dark:border-border-dark mb-4">
          <Compass className="w-8 h-8 text-brand-500" />
        </div>
        <h1 className="text-3xl font-display font-bold">404</h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1 mb-5">
          Страница не найдена
        </p>
        <Link to="/" className="btn-primary inline-flex">
          На главную
        </Link>
      </div>
    </div>
  );
}
