import { apiClient } from "@/shared/api";
import type { SessionView } from "@/entities/session/dto";

export const sessionClient = {
  listForUser: (userId: string) =>
    apiClient
      .get<{ sessions: SessionView[] }>(`/sessions/users/${userId}`)
      .then((r) => r.data.sessions),

  revoke: (sessionId: string) =>
    apiClient.delete(`/sessions/${sessionId}`).then(() => undefined),

  revokeAllForUser: (userId: string) =>
    apiClient.delete(`/sessions/users/${userId}`).then(() => undefined),
};
