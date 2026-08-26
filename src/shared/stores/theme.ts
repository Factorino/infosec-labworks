import { create } from "zustand";
import { persist } from "zustand/middleware";

type ThemeMode = "light" | "dark";

interface ThemeState {
  mode: ThemeMode;
  toggle: () => void;
  set: (mode: ThemeMode) => void;
}

function applyTheme(mode: ThemeMode) {
  document.documentElement.classList.toggle("dark", mode === "dark");
}

export const useThemeStore = create<ThemeState>()(
  persist(
    (set, get) => ({
      mode: "dark",
      toggle: () => {
        const next: ThemeMode = get().mode === "dark" ? "light" : "dark";
        applyTheme(next);
        set({ mode: next });
      },
      set: (mode) => {
        applyTheme(mode);
        set({ mode });
      },
    }),
    {
      name: "infosec-theme",
      onRehydrateStorage: () => (state) => {
        applyTheme(state?.mode ?? "dark");
      },
    },
  ),
);
