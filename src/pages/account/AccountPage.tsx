import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  CalendarClock,
  KeyRound,
  Monitor,
  ShieldCheck,
  UserCircle,
} from "lucide-react";
import { formatDateTime, monthsUntilExpiry } from "@/shared/lib";
import { VARIANT } from "@/shared/config";
import { PageHeader, Spinner, StatCard } from "@/shared/ui";
import { useAuthStore, useCurrentUserFull, useLogout } from "@/entities/auth/controller";
import {
  isAdmin,
  roleLabel,
  statusBadgeClass,
  statusLabel,
} from "@/entities/user/lib";
import { ChangePasswordModal } from "@/features/auth/change-password/ChangePasswordModal";
import { SessionsPanel } from "@/widgets/sessions-panel/SessionsPanel";

export function AccountPage() {
  const navigate = useNavigate();
  const cachedUser = useAuthStore((s) => s.user);
  const logout = useLogout();
  const { data: user, isLoading } = useCurrentUserFull();
  const [pwOpen, setPwOpen] = useState(false);

  if (isLoading || !user) {
    return (
      <div className="flex justify-center py-20">
        <Spinner className="w-8 h-8" />
      </div>
    );
  }

  const admin = isAdmin(user);
  const months = monthsUntilExpiry(
    user.password_changed_at,
    user.password_policy.expires_months,
  );

  const expiryValue =
    user.password_policy.expires_months === 0
      ? "Бессрочный"
      : months === null
        ? "—"
        : months < 0
          ? "Истёк"
          : `≈ ${months} мес.`;

  const handleSelfLoggedOut = () =>
    logout.mutate(undefined, {
      onSettled: () => navigate("/login", { replace: true }),
    });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Мой аккаунт"
        description="Профиль, безопасность и активные сессии"
        icon={<UserCircle className="w-5 h-5" />}
        actions={
          <button onClick={() => setPwOpen(true)} className="btn-primary">
            <KeyRound className="w-4 h-4" />
            Сменить пароль
          </button>
        }
      />

      {/* Identity card */}
      <div className="card p-6">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-brand-600 text-white flex items-center justify-center shadow-glow">
            <span className="font-display font-bold text-xl">
              {user.username.slice(0, 1).toUpperCase()}
            </span>
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="text-xl font-display font-bold font-mono">
                {user.username}
              </h2>
              <span className={admin ? "badge-indigo" : "badge-gray"}>
                {roleLabel(user.role)}
              </span>
              <span className={statusBadgeClass[user.status]}>
                {statusLabel[user.status]}
              </span>
            </div>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5 font-mono">
              ID: {user.id}
            </p>
          </div>
        </div>
      </div>

      {/* Security stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          label="Мин. длина пароля"
          value={user.password_policy.min_length || "—"}
          icon={<ShieldCheck className="w-5 h-5" />}
        />
        <StatCard
          label="Срок действия"
          value={expiryValue}
          tone={months !== null && months < 0 ? "red" : "default"}
          icon={<CalendarClock className="w-5 h-5" />}
        />
        <StatCard
          label="Ограничения пароля"
          value={user.password_policy.restrictions_enabled ? "Включены" : "Выключены"}
          tone={user.password_policy.restrictions_enabled ? "amber" : "default"}
          icon={<ShieldCheck className="w-5 h-5" />}
        />
      </div>

      {user.password_policy.restrictions_enabled && (
        <div className="rounded-xl bg-amber-50 dark:bg-amber-900/15 border border-amber-200 dark:border-amber-900/30 px-4 py-3 text-sm text-amber-700 dark:text-amber-300">
          Правило для пароля: {VARIANT.passwordRuleHint}
        </div>
      )}

      <p className="text-sm text-slate-500 dark:text-slate-400">
        Пароль изменён: {formatDateTime(user.password_changed_at)}
      </p>

      {/* Sessions */}
      <div className="card p-6">
        <div className="flex items-center gap-2 mb-4">
          <Monitor className="w-5 h-5 text-brand-500" />
          <h3 className="font-display font-semibold text-lg">Активные сессии</h3>
        </div>
        <SessionsPanel
          userId={(user.id || cachedUser?.id) as string}
          isOwn
          onSelfLoggedOut={handleSelfLoggedOut}
        />
      </div>

      <ChangePasswordModal
        open={pwOpen}
        onClose={() => setPwOpen(false)}
        user={user}
      />
    </div>
  );
}
