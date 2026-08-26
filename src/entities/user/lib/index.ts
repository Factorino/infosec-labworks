import { ADMIN_USERNAME, USERNAME_RULES } from "@/shared/config";
import {
  UserRoleFlag,
  UserStatus,
  type PasswordPolicyView,
  type UserView,
} from "@/entities/user/dto";

// ── Role helpers (role is a bitmask) ──
export function isAdmin(user: Pick<UserView, "role"> | null | undefined): boolean {
  return !!user && (user.role & UserRoleFlag.ADMIN) !== 0;
}

export function roleLabel(role: number): string {
  return (role & UserRoleFlag.ADMIN) !== 0 ? "Администратор" : "Пользователь";
}

// ── Status helpers ──
export const statusLabel: Record<UserStatus, string> = {
  [UserStatus.PENDING]: "Ожидает входа",
  [UserStatus.ACTIVE]: "Активен",
  [UserStatus.BLOCKED]: "Заблокирован",
};

export const statusBadgeClass: Record<UserStatus, string> = {
  [UserStatus.PENDING]: "badge-amber",
  [UserStatus.ACTIVE]: "badge-green",
  [UserStatus.BLOCKED]: "badge-red",
};

// ── Username validation (mirrors the backend Username value object) ──
export function validateUsername(value: string): string | null {
  const v = value.trim();
  if (!v) return "Имя пользователя не может быть пустым";
  if (v.length < USERNAME_RULES.min)
    return `Не короче ${USERNAME_RULES.min} символов`;
  if (v.length > USERNAME_RULES.max)
    return `Не длиннее ${USERNAME_RULES.max} символов`;
  if (v.toUpperCase() === ADMIN_USERNAME)
    return `«${ADMIN_USERNAME}» — зарезервированное системное имя`;
  if (!USERNAME_RULES.pattern.test(v))
    return "Допустимы латинские буквы, цифры, дефис и подчёркивание";
  return null;
}

// ── Password policy validation (variant: letters + punctuation) ──
// Latin + Cyrillic letters (matches PasswordPolicyService._LETTERS server-side)
const LETTER_RE = /[a-zA-Zа-яА-ЯёЁ]/;
// ASCII punctuation set (matches Python string.punctuation used server-side)
const PUNCT_RE = /[!"#$%&'()*+,\-./:;<=>?@[\\\]^_`{|}~]/;

export function validatePassword(
  password: string,
  policy: PasswordPolicyView,
): string | null {
  if (password.length < policy.min_length)
    return `Пароль должен быть не короче ${policy.min_length} символов`;

  if (!policy.restrictions_enabled) return null;

  const missing: string[] = [];
  if (!LETTER_RE.test(password)) missing.push("хотя бы одну букву");
  if (!PUNCT_RE.test(password)) missing.push("хотя бы один знак препинания");
  if (missing.length) return `Пароль должен содержать: ${missing.join(", ")}`;
  return null;
}
