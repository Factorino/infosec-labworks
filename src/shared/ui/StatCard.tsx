interface Props {
  label: string;
  value: React.ReactNode;
  icon?: React.ReactNode;
  tone?: "default" | "green" | "red" | "amber";
}

const tones = {
  default: "text-brand-600 dark:text-brand-300 bg-brand-50 dark:bg-brand-900/30",
  green:
    "text-emerald-600 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-900/30",
  red: "text-red-600 dark:text-red-300 bg-red-50 dark:bg-red-900/30",
  amber: "text-amber-600 dark:text-amber-300 bg-amber-50 dark:bg-amber-900/30",
};

export function StatCard({ label, value, icon, tone = "default" }: Props) {
  return (
    <div className="card p-5 flex items-center gap-4">
      {icon && (
        <div
          className={`w-11 h-11 rounded-xl flex items-center justify-center flex-shrink-0 ${tones[tone]}`}
        >
          {icon}
        </div>
      )}
      <div className="min-w-0">
        <p className="text-xs uppercase tracking-wide text-slate-400 font-medium">
          {label}
        </p>
        <p className="text-xl font-display font-bold truncate">{value}</p>
      </div>
    </div>
  );
}
