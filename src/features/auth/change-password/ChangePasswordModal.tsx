import { useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { getErrorMessage } from "@/shared/api";
import { Modal, PasswordField } from "@/shared/ui";
import { VARIANT } from "@/shared/config";
import type { UserFullView } from "@/entities/user/dto";
import { validatePassword } from "@/entities/user/lib";
import { useAuthStore, useChangePassword } from "@/entities/auth/controller";

interface Props {
  open: boolean;
  onClose: () => void;
  user: UserFullView;
}

export function ChangePasswordModal({ open, onClose, user }: Props) {
  const navigate = useNavigate();
  const clear = useAuthStore((s) => s.clear);
  const mutation = useChangePassword();
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState<string | null>(null);

  const reset = () => {
    setOldPassword("");
    setNewPassword("");
    setConfirm("");
    setError(null);
  };

  const close = () => {
    reset();
    onClose();
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (newPassword !== confirm) {
      setError("Новый пароль и подтверждение не совпадают");
      return;
    }
    if (newPassword === oldPassword) {
      setError("Новый пароль должен отличаться от старого");
      return;
    }
    const policyError = validatePassword(newPassword, user.password_policy);
    if (policyError) {
      setError(policyError);
      return;
    }

    mutation.mutate(
      {
        userId: user.id,
        request: { old_password: oldPassword, new_password: newPassword },
      },
      {
        onSuccess: () => {
          // The backend revokes every session of this user on password change,
          // including the current one — so the local session is now invalid.
          clear();
          toast.success("Пароль изменён. Войдите заново.");
          navigate("/login", { replace: true });
        },
        onError: (err) => setError(getErrorMessage(err)),
      },
    );
  };

  return (
    <Modal
      open={open}
      onClose={close}
      title="Смена пароля"
      description="После смены потребуется повторный вход во все сессии."
      size="sm"
    >
      <form onSubmit={submit} className="space-y-4">
        <PasswordField
          label="Текущий пароль"
          value={oldPassword}
          onChange={(e) => setOldPassword(e.target.value)}
          autoComplete="current-password"
          autoFocus
        />
        <PasswordField
          label="Новый пароль"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          autoComplete="new-password"
          hint={
            user.password_policy.restrictions_enabled
              ? VARIANT.passwordRuleHint
              : user.password_policy.min_length > 0
                ? `Минимальная длина: ${user.password_policy.min_length}`
                : undefined
          }
        />
        <PasswordField
          label="Повторите новый пароль"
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
            {mutation.isPending ? "Сохранение..." : "Сменить пароль"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
