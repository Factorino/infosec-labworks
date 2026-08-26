import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { KeyRound } from "lucide-react";
import toast from "react-hot-toast";
import { getErrorMessage } from "@/shared/api";
import { detectDeviceName } from "@/shared/lib";
import { VARIANT } from "@/shared/config";
import { PasswordField, Spinner } from "@/shared/ui";
import { useAuthStore, useChangePasswordWithToken } from "@/entities/auth/controller";

interface Props {
  token: string;
  firstLogin?: boolean;
}

export function SetPasswordForm({ token, firstLogin }: Props) {
  const navigate = useNavigate();
  const setSession = useAuthStore((s) => s.setSession);
  const mutation = useChangePasswordWithToken();
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState<string | null>(null);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (password !== confirm) {
      setError("Пароли не совпадают");
      return;
    }
    mutation.mutate(
      { token, new_password: password, device_name: detectDeviceName() },
      {
        onSuccess: (data) => {
          setSession(data.session.id, data.user);
          toast.success(firstLogin ? "Пароль установлен" : "Пароль изменён");
          navigate("/", { replace: true });
        },
        // The server enforces the policy; surface its message inline.
        onError: (err) => setError(getErrorMessage(err)),
      },
    );
  };

  return (
    <form onSubmit={submit} className="space-y-4">
      <PasswordField
        label="Новый пароль"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        autoComplete="new-password"
        autoFocus
        hint={VARIANT.passwordRuleHint}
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

      <button
        type="submit"
        disabled={mutation.isPending || !password || !confirm}
        className="btn-primary w-full"
      >
        {mutation.isPending ? (
          <Spinner className="w-4 h-4" />
        ) : (
          <KeyRound className="w-4 h-4" />
        )}
        {mutation.isPending ? "Сохранение..." : "Сохранить и войти"}
      </button>
    </form>
  );
}
