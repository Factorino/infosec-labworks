interface Props {
  className?: string;
}

export function Spinner({ className = "w-5 h-5" }: Props) {
  return (
    <div
      className={`border-2 border-brand-500/30 border-t-brand-500 rounded-full animate-spin ${className}`}
      role="status"
      aria-label="Загрузка"
    />
  );
}
