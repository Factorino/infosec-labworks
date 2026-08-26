import { ShieldCheck } from "lucide-react";
import { Modal } from "@/shared/ui";
import { APP, VARIANT } from "@/shared/config";

interface Props {
  open: boolean;
  onClose: () => void;
}

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-baseline gap-1 sm:gap-3 py-2 border-b border-border-light/60 dark:border-border-dark/60 last:border-0">
      <span className="text-xs uppercase tracking-wide text-slate-400 sm:w-44 flex-shrink-0">
        {label}
      </span>
      <span className="text-sm text-slate-700 dark:text-slate-200">{value}</span>
    </div>
  );
}

export function AboutDialog({ open, onClose }: Props) {
  return (
    <Modal open={open} onClose={onClose} title="О программе" size="md">
      <div className="space-y-5">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-2xl bg-brand-600 text-white flex items-center justify-center shadow-glow">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <p className="font-display font-bold text-lg leading-tight">
              {APP.name}
            </p>
            <p className="text-sm text-slate-500 dark:text-slate-400">
              {APP.subtitle}
            </p>
          </div>
        </div>

        <div>
          <Row label="Лабораторная работа" value="ИБ №1 — парольная аутентификация и разграничение полномочий" />
          <Row label="Автор" value={APP.author} />
          <Row label="Группа" value={APP.group} />
          <Row label="Вариант" value={`№${VARIANT.number}`} />
          <Row label="Ограничение на пароль" value={VARIANT.passwordRule} />
          <Row label="Шифрование файла" value={VARIANT.cipherNote} />
          <Row label="Хеширование пароля" value={VARIANT.hashNote} />
          <Row
            label="Аутентификация"
            value="Сессионная (заголовок X-Session-ID), серверная проверка хэшей"
          />
        </div>

        <p className="text-xs text-slate-400 leading-relaxed">
          Учётные данные хранятся на стороне сервера в зашифрованном виде; пароли —
          в форме хэш-кода. Клиент дублирует проверку ограничений на пароль,
          итоговую валидацию выполняет сервер.
        </p>

        <button onClick={onClose} className="btn-primary w-full">
          Закрыть
        </button>
      </div>
    </Modal>
  );
}
