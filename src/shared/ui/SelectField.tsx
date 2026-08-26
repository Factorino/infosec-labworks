interface Option {
  value: string | number;
  label: string;
}

interface Props
  extends Omit<React.SelectHTMLAttributes<HTMLSelectElement>, "value"> {
  label?: string;
  options: Option[];
  error?: string;
  value?: string | number;
  placeholder?: string;
}

export function SelectField({
  label,
  options,
  error,
  placeholder,
  className = "",
  ...rest
}: Props) {
  return (
    <div className="space-y-1.5">
      {label && <label className="label">{label}</label>}
      <select
        {...rest}
        className={`input-field appearance-none ${error ? "!border-red-500" : ""} ${className}`}
      >
        {placeholder && <option value="">{placeholder}</option>}
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
      {error && <p className="text-xs text-red-500">{error}</p>}
    </div>
  );
}
