/**
 * Static, build-time configuration for the infosec frontend.
 * Values that describe the lab variant live here so the "About" dialog and the
 * client-side password validator stay in sync with the backend.
 */

export const APP = {
  name: "infosec",
  fullName: "infosec — система контроля доступа",
  subtitle: "Парольная аутентификация и разграничение полномочий",
  author: "Масенькин Максим Сергеевич",
  group: "ПИбд-41",
  apiBaseUrl: import.meta.env.VITE_API_URL || "/api",
} as const;

/**
 * Individual lab variant. The password-restriction rule is enforced by the
 * backend and mirrored locally by validatePassword(); the crypto row of the
 * variant is server-side and shown in the "About" dialog as assigned.
 */
export const VARIANT = {
  number: 20,
  passwordRule: "Наличие букв и знаков препинания",
  passwordRuleHint:
    "Пароль должен содержать хотя бы одну букву и хотя бы один знак препинания.",
  cipherNote: "DES в режиме OFB, без добавления случайного значения к ключу",
  hashNote: "MD5",
} as const;

/** Reserved system administrator login (see backend Username value object). */
export const ADMIN_USERNAME = "ADMIN";

/** Header the backend expects the session id in (see api/dependencies.py). */
export const SESSION_HEADER = "X-Session-ID";

/** Username constraints mirrored from the backend domain rules. */
export const USERNAME_RULES = {
  min: 3,
  max: 30,
  pattern: /^[a-zA-Z0-9_-]+$/,
} as const;
