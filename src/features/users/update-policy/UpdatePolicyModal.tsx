import { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
import { VARIANT } from "@/shared/config";
import { FormField, Modal, Toggle } from "@/shared/ui";
import type { UserFullView } from "@/entities/user/dto";
import { useUpdatePasswordPolicy } from "@/entities/user/controller";

interface Props {
  open: boolean;
  onClose: () => void;
  user: UserFullView | null;
}

export function UpdatePolicyModal({ open, onClose, user }: Props) {
  const mutation = useUpdatePasswordPolicy();
  const [minLength, setMinLength] = useState(0);
  const [expiresMonths, setExpiresMonths] = useState(0);
  const [restrictions, setRestrictions] = useState(false);

  // Prefill from the selected user whenever the dialog opens.
  useEffect(() => {
    if (user) {
      setMinLength(user.password_policy.min_length);
      setExpiresMonths(user.password_policy.expires_months);
      setRestrictions(user.password_policy.restrictions_enabled);
    }
  }, [user, open]);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return;
    mutation.mutate(
      {
        id: user.id,
        policy: {
          min_length: Math.max(0, Number(minLength) || 0),
          expires_months: Math.max(0, Number(expiresMonths) || 0),
          restrictions_enabled: restrictions,
        },
      },
      { onSuccess: onClose },
    );
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Парольная политика"
      description={user ? `Пользователь: ${user.username}` : undefined}
      size="sm"
    >
      <form onSubmit={submit} className="space-y-5">
        <FormField
          label="Минимальная длина пароля"
          type="number"
          min={0}
          value={minLength}
          onChange={(e) => setMinLength(Number(e.target.value))}
          hint="0 — без ограничения длины (пароль может быть пустым)"
        />
        <FormField
          label="Срок действия пароля (мес.)"
          type="number"
          min={0}
          value={expiresMonths}
          onChange={(e) => setExpiresMonths(Number(e.target.value))}
          hint="0 — бессрочный пароль"
        />
        <div className="rounded-xl border border-border-light dark:border-border-dark p-4">
          <Toggle
            checked={restrictions}
            onChange={setRestrictions}
            label="Ограничения на пароль"
            description={VARIANT.passwordRule}
          />
        </div>

        <div className="flex gap-3 pt-1">
          <button type="button" onClick={onClose} className="btn-secondary flex-1">
            Отмена
          </button>
          <button
            type="submit"
            disabled={mutation.isPending}
            className="btn-primary flex-1"
          >
            <ShieldCheck className="w-4 h-4" />
            {mutation.isPending ? "Сохранение..." : "Сохранить"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
