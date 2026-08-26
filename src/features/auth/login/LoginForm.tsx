import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { LogIn } from "lucide-react";
import toast from "react-hot-toast";
import { getErrorDetail, getErrorMessage, getErrorType } from "@/shared/api";
import { detectDeviceName } from "@/shared/lib";
import { FormField, PasswordField, Spinner } from "@/shared/ui";
import { AuthErrorType } from "@/entities/auth/dto";
import { useAuthStore, useLogin } from "@/entities/auth/controller";

export function LoginForm() {
  const navigate = useNavigate();
  const setSession = useAuthStore((s) => s.setSession);
  const login = useLogin();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [formError, setFormError] = useState<string | null>(null);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    login.mutate(
      { username, password, device_name: detectDeviceName() },
      {
        onSuccess: (data) => {
          setSession(data.session.id, data.user);
          toast.success("Вход выполнен");
          navigate("/", { replace: true });
        },
        onError: (error) => {
          const type = getErrorType(error);
          if (type === AuthErrorType.PASSWORD_CHANGE_REQUIRED) {
            const token = getErrorDetail(error).token as string | undefined;
            if (token) {
              toast("Требуется задать новый пароль", { icon: "🔐" });
              navigate(
                `/set-password?token=${encodeURIComponent(token)}&first=1`,
              );
              return;
            }
          }
          if (type === AuthErrorType.TOO_MANY_ATTEMPTS) {
            setFormError("Слишком много неудачных попыток. Попробуйте позже.");
            return;
          }
          if (type === AuthErrorType.USER_BLOCKED) {
            setFormError("Учётная запись заблокирована администратором.");
            return;
          }
          setFormError(getErrorMessage(error));
        },
      },
    );
  };

  return (
    <form onSubmit={submit} className="space-y-4">
      <FormField
        label="Имя пользователя"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        placeholder="Ваш логин"
        autoComplete="username"
        autoFocus
        required
      />
      <PasswordField
        label="Пароль"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="••••••••"
        autoComplete="current-password"
      />

      {formError && (
        <div className="rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-900/40 px-3 py-2 text-sm text-red-600 dark:text-red-300">
          {formError}
        </div>
      )}

      <button
        type="submit"
        disabled={login.isPending || !username}
        className="btn-primary w-full"
      >
        {login.isPending ? <Spinner className="w-4 h-4" /> : <LogIn className="w-4 h-4" />}
        {login.isPending ? "Вход..." : "Войти"}
      </button>
    </form>
  );
}
