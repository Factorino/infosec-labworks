import { Eye, EyeOff, Lock } from "lucide-react";
import { forwardRef, useState } from "react";

interface Props
  extends Omit<React.InputHTMLAttributes<HTMLInputElement>, "type"> {
  label?: string;
  error?: string;
  hint?: string;
}

/**
 * Password input. By default characters are masked (rendered as '*'-style
 * dots, per the lab requirement); a reveal toggle is offered for convenience.
 */
export const PasswordField = forwardRef<HTMLInputElement, Props>(
  ({ label, error, hint, className = "", ...rest }, ref) => {
    const [visible, setVisible] = useState(false);
    return (
      <div className="space-y-1.5">
        {label && <label className="label">{label}</label>}
        <div className="relative">
          <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none" />
          <input
            ref={ref}
            type={visible ? "text" : "password"}
            {...rest}
            className={`input-field pl-10 pr-10 ${error ? "!border-red-500 !ring-red-500/20" : ""} ${className}`}
          />
          <button
            type="button"
            onClick={() => setVisible((v) => !v)}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
            aria-label={visible ? "Скрыть пароль" : "Показать пароль"}
            tabIndex={-1}
          >
            {visible ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
          </button>
        </div>
        {error ? (
          <p className="text-xs text-red-500">{error}</p>
        ) : (
          hint && <p className="text-xs text-slate-400">{hint}</p>
        )}
      </div>
    );
  },
);
PasswordField.displayName = "PasswordField";
