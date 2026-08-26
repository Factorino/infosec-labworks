import { ConfirmDialog } from "@/shared/ui";
import { UserStatus, type UserFullView } from "@/entities/user/dto";
import { useSetUserBlocked } from "@/entities/user/controller";

interface Props {
  user: UserFullView | null;
  onClose: () => void;
}

export function ToggleBlockDialog({ user, onClose }: Props) {
  const mutation = useSetUserBlocked();
  const willBlock = user?.status !== UserStatus.BLOCKED;

  return (
    <ConfirmDialog
      open={!!user}
      onClose={onClose}
      onConfirm={() =>
        user &&
        mutation.mutate(
          { id: user.id, blocked: willBlock },
          { onSuccess: onClose },
        )
      }
      title={willBlock ? "Заблокировать пользователя" : "Разблокировать пользователя"}
      message={
        user
          ? willBlock
            ? `Пользователь «${user.username}» не сможет входить в систему, активные сессии будут завершены.`
            : `Пользователь «${user.username}» снова сможет входить в систему.`
          : ""
      }
      confirmText={willBlock ? "Заблокировать" : "Разблокировать"}
      tone={willBlock ? "danger" : "primary"}
      isLoading={mutation.isPending}
    />
  );
}
