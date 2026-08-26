import { useState } from "react";
import toast from "react-hot-toast";
import { useQueryClient } from "@tanstack/react-query";
import { getErrorMessage } from "@/shared/api";
import { Modal, PasswordField } from "@/shared/ui";
import { VARIANT } from "@/shared/config";
import type { UserFullView } from "@/entities/user/dto";
import { validatePassword } from "@/entities/user/lib";
import { userKeys } from "@/entities/user/controller";
import { useChangePassword } from "@/entities/auth/controller";

interface Props {
  open: boolean;
  onClose: () => void;
  user: UserFullView | null;
}

export function ChangeUserPasswordModal({ open, onClose, user }: Props) {
  const qc = useQueryClient();
  const mutation = useChangePassword();
  const [newPassword, setNewPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState<string | null>(null);

  const close = () => {
    setNewPassword("");
    setConfirm("");
    setError(null);
    onClose();
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return;
    setError(null);

    if (newPassword !== confirm) {
      setError("Пароль и подтверждение не совпадают");
      return;
    }
    const policyError = validatePassword(newPassword, user.password_policy);
    if (policyError) {
      setError(policyError);
      return;
    }

    mutation.mutate(
      // Admin path: old_password is null.
      { userId: user.id, request: { old_password: null, new_password: newPassword } },
      {
        onSuccess: () => {
          qc.invalidateQueries({ queryKey: userKeys.all });
          toast.success("Пароль пользователя изменён");
          close();
        },
        onError: (err) => setError(getErrorMessage(err)),
      },
    );
  };

  return (
    <Modal
      open={open}
      onClose={close}
      title="Смена пароля пользователя"
      description={user ? `Пользователь: ${user.username}` : undefined}
      size="sm"
    >
      <form onSubmit={submit} className="space-y-4">
        <PasswordField
          label="Новый пароль"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          autoComplete="new-password"
          autoFocus
          hint={
            user?.password_policy.restrictions_enabled
              ? VARIANT.passwordRuleHint
              : user && user.password_policy.min_length > 0
                ? `Минимальная длина: ${user.password_policy.min_length}`
                : undefined
          }
        />
        <PasswordField
          label="Повторите пароль"
          value={confirm}
          onChange={(e) => setConfirm(e.target.value)}
          autoComplete="new-password"
        />

        {error && (
          <div className="rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-900/40 px-3 py-2 text-sm text-red-600 dark:text-red-300">
            {error}
          </div>
        )}

        <div className="flex gap-3 pt-1">
          <button type="button" onClick={close} className="btn-secondary flex-1">
            Отмена
          </button>
          <button
            type="submit"
            disabled={mutation.isPending || !newPassword}
            className="btn-primary flex-1"
          >
            {mutation.isPending ? "Сохранение..." : "Изменить"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
