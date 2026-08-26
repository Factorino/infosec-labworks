import { useState } from "react";
import { UserPlus } from "lucide-react";
import { getErrorMessage } from "@/shared/api";
import { FormField, Modal } from "@/shared/ui";
import { validateUsername } from "@/entities/user/lib";
import { useCreateUser } from "@/entities/user/controller";

interface Props {
  open: boolean;
  onClose: () => void;
}

export function CreateUserModal({ open, onClose }: Props) {
  const create = useCreateUser();
  const [username, setUsername] = useState("");
  const [error, setError] = useState<string | null>(null);

  const close = () => {
    setUsername("");
    setError(null);
    onClose();
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const validation = validateUsername(username);
    if (validation) {
      setError(validation);
      return;
    }
    create.mutate(
      { username: username.trim() },
      {
        onSuccess: close,
        onError: (err) => setError(getErrorMessage(err)),
      },
    );
  };

  return (
    <Modal
      open={open}
      onClose={close}
      title="Новый пользователь"
      description="Создаётся с пустым паролем. Первый вход — с пустым паролем, затем система потребует задать новый."
      size="sm"
    >
      <form onSubmit={submit} className="space-y-4">
        <FormField
          label="Имя пользователя"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          error={error ?? undefined}
          placeholder="например, ivanov"
          hint="3–30 символов: латиница, цифры, дефис, подчёркивание"
          autoFocus
        />
        <div className="flex gap-3 pt-1">
          <button type="button" onClick={close} className="btn-secondary flex-1">
            Отмена
          </button>
          <button
            type="submit"
            disabled={create.isPending || !username}
            className="btn-primary flex-1"
          >
            <UserPlus className="w-4 h-4" />
            {create.isPending ? "Создание..." : "Создать"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
