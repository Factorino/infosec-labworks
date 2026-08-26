import { useState } from "react";
import { Laptop, Power, ShieldOff } from "lucide-react";
import { getSessionId } from "@/shared/api";
import { formatDateTime, formatRelative } from "@/shared/lib";
import { EmptyState, Spinner } from "@/shared/ui";
import type { SessionView } from "@/entities/session/dto";
import { useUserSessions } from "@/entities/session/controller";
import { RevokeSessionDialog } from "@/features/sessions/revoke-session/RevokeSessionDialog";
import { RevokeAllDialog } from "@/features/sessions/revoke-all/RevokeAllDialog";

interface Props {
  userId: string;
  /** When viewing your own sessions, pass true so the current one is detectable. */
  isOwn?: boolean;
  onSelfLoggedOut?: () => void;
}

export function SessionsPanel({ userId, isOwn, onSelfLoggedOut }: Props) {
  const { data: sessions, isLoading } = useUserSessions(userId);
  const currentId = isOwn ? getSessionId() : null;
  const [toRevoke, setToRevoke] = useState<SessionView | null>(null);
  const [revokeAllOpen, setRevokeAllOpen] = useState(false);

  if (isLoading) {
    return (
      <div className="flex justify-center py-10">
        <Spinner />
      </div>
    );
  }

  if (!sessions || sessions.length === 0) {
    return (
      <EmptyState
        icon={<ShieldOff className="w-12 h-12 text-slate-300 dark:text-slate-700" />}
        title="Активных сессий нет"
        description="Сейчас нет ни одного входа в систему под этой учётной записью."
      />
    );
  }

  // Show the current session first.
  const ordered = [...sessions].sort((a, b) =>
    a.id === currentId ? -1 : b.id === currentId ? 1 : 0,
  );

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Активных сессий: {sessions.length}
        </p>
        {sessions.length > 0 && (
          <button
            onClick={() => setRevokeAllOpen(true)}
            className="btn-ghost btn-sm text-red-500"
          >
            <Power className="w-3.5 h-3.5" />
            Завершить все
          </button>
        )}
      </div>

      <ul className="space-y-2">
        {ordered.map((s) => {
          const isCurrent = s.id === currentId;
          return (
            <li
              key={s.id}
              className="flex items-center gap-3 rounded-xl border border-border-light dark:border-border-dark px-4 py-3"
            >
              <div className="w-9 h-9 rounded-lg bg-slate-100 dark:bg-slate-800 flex items-center justify-center flex-shrink-0">
                <Laptop className="w-4 h-4 text-slate-500" />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium truncate">
                    {s.device_name || "Неизвестное устройство"}
                  </span>
                  {isCurrent && (
                    <span className="badge-green">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse-dot" />
                      Текущая
                    </span>
                  )}
                </div>
                <p className="text-xs text-slate-400 font-mono truncate">
                  {s.ip_address || "IP неизвестен"} · вход {formatDateTime(s.created_at)}
                </p>
                <p className="text-xs text-slate-400">
                  активность {formatRelative(s.last_activity)}
                </p>
              </div>
              <button
                onClick={() => setToRevoke(s)}
                className="btn-ghost btn-icon btn-sm text-red-500 flex-shrink-0"
                title="Завершить сессию"
              >
                <Power className="w-4 h-4" />
              </button>
            </li>
          );
        })}
      </ul>

      <RevokeSessionDialog
        session={toRevoke}
        isCurrent={!!toRevoke && toRevoke.id === currentId}
        onClose={() => setToRevoke(null)}
        onSelfRevoked={onSelfLoggedOut}
      />
      <RevokeAllDialog
        open={revokeAllOpen}
        userId={userId}
        includesCurrent={isOwn}
        onClose={() => setRevokeAllOpen(false)}
        onSelfRevoked={onSelfLoggedOut}
      />
    </div>
  );
}
