import { Moon, Sun } from "lucide-react";
import { useThemeStore } from "@/shared/stores/theme";

interface Props {
  className?: string;
}

export function ThemeToggle({ className = "btn-ghost btn-icon btn-sm" }: Props) {
  const mode = useThemeStore((s) => s.mode);
  const toggle = useThemeStore((s) => s.toggle);
  return (
    <button
      onClick={toggle}
      className={className}
      title={mode === "dark" ? "Светлая тема" : "Тёмная тема"}
      aria-label="Переключить тему"
    >
      {mode === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
    </button>
  );
}
