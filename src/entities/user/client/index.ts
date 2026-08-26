import { apiClient } from "@/shared/api";
import type { Page, SearchRequest } from "@/shared/types";
import type {
  CreateUserRequest,
  UpdatePasswordPolicyRequest,
  UserFullView,
  UserView,
} from "@/entities/user/dto";

/**
 * Thin transport layer for the /users resource. No React, no state — just
 * promises that resolve to DTOs. Orchestration lives in the controller.
 */
export const userClient = {
  me: () =>
    apiClient
      .get<{ user: UserFullView }>("/users/me")
      .then((r) => r.data.user),

  getById: (id: string) =>
    apiClient
      .get<{ user: UserFullView }>(`/users/${id}`)
      .then((r) => r.data.user),

  search: (request: SearchRequest) =>
    apiClient
      .post<{ result: Page<UserFullView> }>("/users/search", request)
      .then((r) => r.data.result),

  create: (request: CreateUserRequest) =>
    apiClient
      .post<{ user: UserView }>("/users", request)
      .then((r) => r.data.user),

  delete: (id: string) => apiClient.delete(`/users/${id}`).then(() => undefined),

  block: (id: string) =>
    apiClient.post(`/users/${id}/block`).then(() => undefined),

  unblock: (id: string) =>
    apiClient.post(`/users/${id}/unblock`).then(() => undefined),

  updatePasswordPolicy: (id: string, request: UpdatePasswordPolicyRequest) =>
    apiClient
      .put(`/users/${id}/password-policy`, request)
      .then(() => undefined),
};
