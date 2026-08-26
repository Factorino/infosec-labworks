import { ConfirmDialog } from "@/shared/ui";
import { useRevokeAllSessions } from "@/entities/session/controller";

interface Props {
  open: boolean;
  userId: string | null;
  /** true when revoking the current user's own sessions (forces self logout). */
  includesCurrent?: boolean;
  onClose: () => void;
  onSelfRevoked?: () => void;
}

export function RevokeAllDialog({
  open,
  userId,
  includesCurrent,
  onClose,
  onSelfRevoked,
}: Props) {
  const revokeAll = useRevokeAllSessions();
  return (
    <ConfirmDialog
      open={open}
      onClose={onClose}
      onConfirm={() =>
        userId &&
        revokeAll.mutate(userId, {
          onSuccess: () => {
            onClose();
            if (includesCurrent) onSelfRevoked?.();
          },
        })
      }
      title="Завершить все сессии"
      message={
        includesCurrent
          ? "Все сессии, включая текущую, будут завершены. Вам потребуется войти заново."
          : "Все активные сессии пользователя будут завершены."
      }
      confirmText="Завершить все"
      isLoading={revokeAll.isPending}
    />
  );
}
