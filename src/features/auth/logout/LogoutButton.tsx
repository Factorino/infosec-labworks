import { LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useLogout } from "@/entities/auth/controller";

interface Props {
  className?: string;
  iconOnly?: boolean;
}

export function LogoutButton({ className = "", iconOnly }: Props) {
  const navigate = useNavigate();
  const logout = useLogout();

  const onClick = () =>
    logout.mutate(undefined, {
      onSettled: () => navigate("/login", { replace: true }),
    });

  return (
    <button
      onClick={onClick}
      disabled={logout.isPending}
      className={className || "btn-ghost btn-icon btn-sm text-red-500"}
      title="Выйти"
    >
      <LogOut className="w-4 h-4" />
      {!iconOnly && <span>Выйти</span>}
    </button>
  );
}
