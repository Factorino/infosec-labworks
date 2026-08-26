import type { SessionView } from "@/entities/session/dto";
import type { UserView } from "@/entities/user/dto";

export interface LoginRequest {
  username: string;
  password: string;
  device_name?: string | null;
  ip_address?: string | null;
}

/** Returned by /auth/login and /auth/change-password-with-token. */
export interface AuthSuccessResponse {
  session: SessionView;
  user: UserView;
}

/** Body for /auth/change-password/{user_id}. old_password = null when an admin changes another user. */
export interface ChangePasswordRequest {
  old_password: string | null;
  new_password: string;
}

export interface ChangePasswordWithTokenRequest {
  token: string;
  new_password: string;
  device_name?: string | null;
  ip_address?: string | null;
}

/** Discriminating error_type values the backend can emit on /auth/login. */
export const AuthErrorType = {
  INVALID_CREDENTIALS: "InvalidCredentialsError",
  USER_BLOCKED: "UserBlockedError",
  TOO_MANY_ATTEMPTS: "TooManyAttemptsError",
  PASSWORD_CHANGE_REQUIRED: "PasswordChangeRequiredError",
} as const;
