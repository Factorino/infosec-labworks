import { ConfirmDialog } from "@/shared/ui";
import type { SessionView } from "@/entities/session/dto";
import { useRevokeSession } from "@/entities/session/controller";

interface Props {
  session: SessionView | null;
  isCurrent: boolean;
  onClose: () => void;
  /** Called after the *current* session was revoked (caller should log out). */
  onSelfRevoked?: () => void;
}

export function RevokeSessionDialog({
  session,
  isCurrent,
  onClose,
  onSelfRevoked,
}: Props) {
  const revoke = useRevokeSession();
  return (
    <ConfirmDialog
      open={!!session}
      onClose={onClose}
      onConfirm={() =>
        session &&
        revoke.mutate(session.id, {
          onSuccess: () => {
            onClose();
            if (isCurrent) onSelfRevoked?.();
          },
        })
      }
      title="Завершить сессию"
      message={
        isCurrent
          ? "Это ваша текущая сессия — после завершения вы выйдете из системы."
          : "Сессия будет завершена, устройство потребует повторного входа."
      }
      confirmText="Завершить"
      isLoading={revoke.isPending}
    />
  );
}
