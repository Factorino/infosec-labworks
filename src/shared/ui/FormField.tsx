import { forwardRef } from "react";

interface Props extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  hint?: string;
}

export const FormField = forwardRef<HTMLInputElement, Props>(
  ({ label, error, hint, className = "", ...rest }, ref) => (
    <div className="space-y-1.5">
      {label && <label className="label">{label}</label>}
      <input
        ref={ref}
        {...rest}
        className={`input-field ${error ? "!border-red-500 !ring-red-500/20" : ""} ${className}`}
      />
      {error ? (
        <p className="text-xs text-red-500">{error}</p>
      ) : (
        hint && <p className="text-xs text-slate-400">{hint}</p>
      )}
    </div>
  ),
);
FormField.displayName = "FormField";
