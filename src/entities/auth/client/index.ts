import { apiClient } from "@/shared/api";
import type {
  AuthSuccessResponse,
  ChangePasswordRequest,
  ChangePasswordWithTokenRequest,
  LoginRequest,
} from "@/entities/auth/dto";

export const authClient = {
  login: (request: LoginRequest) =>
    apiClient
      .post<AuthSuccessResponse>("/auth/login", request)
      .then((r) => r.data),

  logout: () => apiClient.post("/auth/logout").then(() => undefined),

  changePassword: (userId: string, request: ChangePasswordRequest) =>
    apiClient
      .post(`/auth/change-password/${userId}`, request)
      .then(() => undefined),

  changePasswordWithToken: (request: ChangePasswordWithTokenRequest) =>
    apiClient
      .post<AuthSuccessResponse>("/auth/change-password-with-token", request)
      .then((r) => r.data),
};
