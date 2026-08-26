import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  ChevronLeft,
  Info,
  Menu,
  ShieldCheck,
  UserCircle,
  Users,
  X,
} from "lucide-react";
import { APP } from "@/shared/config";
import { useAuthStore } from "@/entities/auth/controller";
import { isAdmin, roleLabel } from "@/entities/user/lib";
import { ThemeToggle } from "@/widgets/theme-toggle/ThemeToggle";
import { AboutDialog } from "@/widgets/about-dialog/AboutDialog";
import { LogoutButton } from "@/features/auth/logout/LogoutButton";

interface NavItem {
  to: string;
  label: string;
  icon: React.ReactNode;
  adminOnly?: boolean;
}

const NAV: NavItem[] = [
  { to: "/", label: "Мой аккаунт", icon: <UserCircle className="w-5 h-5" /> },
  {
    to: "/users",
    label: "Пользователи",
    icon: <Users className="w-5 h-5" />,
    adminOnly: true,
  },
];

export function AppLayout() {
  const user = useAuthStore((s) => s.user);
  const admin = isAdmin(user);
  const [open, setOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [aboutOpen, setAboutOpen] = useState(false);

  const items = NAV.filter((i) => !i.adminOnly || admin);

  return (
    <div className="min-h-screen flex">
      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/40 lg:hidden"
          onClick={() => setOpen(false)}
        />
      )}

      <aside
        className={`fixed lg:sticky top-0 h-screen z-50 flex flex-col bg-card-light dark:bg-card-dark border-r border-border-light dark:border-border-dark transition-all duration-300 ${
          open ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        } ${collapsed ? "w-[72px]" : "w-64"}`}
      >
        <div
          className={`flex items-center gap-3 px-4 h-16 border-b border-border-light dark:border-border-dark flex-shrink-0 ${collapsed ? "justify-center" : ""}`}
        >
          <div className="w-9 h-9 rounded-xl bg-brand-600 text-white flex items-center justify-center flex-shrink-0 shadow-glow">
            <ShieldCheck className="w-5 h-5" />
          </div>
          {!collapsed && (
            <span className="font-display font-bold text-lg">{APP.name}</span>
          )}
          <button
            onClick={() => setOpen(false)}
            className="lg:hidden ml-auto btn-ghost btn-icon btn-sm"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <nav className="flex-1 py-3 px-2 space-y-0.5 overflow-y-auto">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              onClick={() => setOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${collapsed ? "justify-center" : ""} ${
                  isActive
                    ? "bg-brand-50 dark:bg-brand-900/25 text-brand-700 dark:text-brand-300"
                    : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                }`
              }
              title={collapsed ? item.label : undefined}
            >
              {item.icon}
              {!collapsed && item.label}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-border-light dark:border-border-dark p-3 space-y-2 flex-shrink-0">
          <button
            onClick={() => setCollapsed((c) => !c)}
            className="hidden lg:flex btn-ghost btn-sm w-full justify-center"
          >
            <ChevronLeft
              className={`w-4 h-4 transition-transform ${collapsed ? "rotate-180" : ""}`}
            />
          </button>

          {!collapsed && user && (
            <div className="px-2 py-1.5">
              <p className="text-sm font-mono font-medium truncate">
                {user.username}
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                {roleLabel(user.role)}
              </p>
            </div>
          )}

          <div className={`flex ${collapsed ? "flex-col" : ""} gap-1`}>
            <button
              onClick={() => setAboutOpen(true)}
              className="btn-ghost btn-icon btn-sm flex-1"
              title="О программе"
            >
              <Info className="w-4 h-4" />
            </button>
            <ThemeToggle className="btn-ghost btn-icon btn-sm flex-1" />
            <LogoutButton iconOnly className="btn-ghost btn-icon btn-sm flex-1 text-red-500" />
          </div>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <header className="lg:hidden sticky top-0 z-30 h-14 bg-surface-light/80 dark:bg-surface-dark/80 backdrop-blur-xl border-b border-border-light dark:border-border-dark flex items-center px-4 gap-3">
          <button
            onClick={() => setOpen(true)}
            className="btn-ghost btn-icon btn-sm"
          >
            <Menu className="w-5 h-5" />
          </button>
          <span className="font-display font-bold">{APP.name}</span>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-6xl w-full mx-auto animate-fade-in">
          <Outlet />
        </main>
      </div>

      <AboutDialog open={aboutOpen} onClose={() => setAboutOpen(false)} />
    </div>
  );
}
