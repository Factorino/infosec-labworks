// ─────────────────────────────────────────────────────────────────────────────
// User DTOs — exact shapes returned by the backend.
//
//  • role is a Flag-enum bitmask: USER = 1, ADMIN = 2 (3 = both).
//  • status is a string enum.
//  • UserFullView additionally carries the password policy and the moment the
//    password was last changed (null = never set yet → status "pending").
// ─────────────────────────────────────────────────────────────────────────────

export enum UserRoleFlag {
  USER = 1,
  ADMIN = 2,
}

export enum UserStatus {
  PENDING = "pending",
  ACTIVE = "active",
  BLOCKED = "blocked",
}

export interface PasswordPolicyView {
  min_length: number;
  /** 0 = пароль бессрочный */
  expires_months: number;
  /** ограничения на выбираемые пароли (вариант: буквы + знаки препинания) */
  restrictions_enabled: boolean;
}

/** Compact projection returned by login / create. */
export interface UserView {
  id: string;
  username: string;
  role: number; // bitmask, see UserRoleFlag
  status: UserStatus;
}

/** Full projection returned by /users/me, /users/{id} and search. */
export interface UserFullView extends UserView {
  password_changed_at: string | null;
  password_policy: PasswordPolicyView;
}

// ── Request payloads ──
export interface CreateUserRequest {
  username: string;
}

export interface UpdatePasswordPolicyRequest {
  min_length: number;
  expires_months: number;
  restrictions_enabled: boolean;
}

// ── Field names accepted by the backend search endpoint ──
export type UserFilterField =
  | "username"
  | "role"
  | "status"
  | "password_changed_at";
export type UserSortField = UserFilterField;
