import { ConfirmDialog } from "@/shared/ui";
import type { UserFullView } from "@/entities/user/dto";
import { useDeleteUser } from "@/entities/user/controller";

interface Props {
  user: UserFullView | null;
  onClose: () => void;
}

export function DeleteUserDialog({ user, onClose }: Props) {
  const del = useDeleteUser();
  return (
    <ConfirmDialog
      open={!!user}
      onClose={onClose}
      onConfirm={() =>
        user && del.mutate(user.id, { onSuccess: onClose })
      }
      title="Удалить пользователя"
      message={
        user
          ? `Пользователь «${user.username}» и все его сессии будут удалены безвозвратно.`
          : ""
      }
      confirmText="Удалить"
      isLoading={del.isPending}
    />
  );
}
