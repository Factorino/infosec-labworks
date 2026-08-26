import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import toast from "react-hot-toast";
import { sessionClient } from "@/entities/session/client";

export const sessionKeys = {
  all: ["sessions"] as const,
  forUser: (userId: string) => ["sessions", userId] as const,
};

export function useUserSessions(userId: string | null) {
  return useQuery({
    queryKey: sessionKeys.forUser(userId ?? "none"),
    queryFn: () => sessionClient.listForUser(userId as string),
    enabled: !!userId,
  });
}

function useSessionsInvalidation() {
  const qc = useQueryClient();
  return () => qc.invalidateQueries({ queryKey: sessionKeys.all });
}

export function useRevokeSession() {
  const invalidate = useSessionsInvalidation();
  return useMutation({
    mutationFn: (sessionId: string) => sessionClient.revoke(sessionId),
    onSuccess: () => {
      invalidate();
      toast.success("Сессия завершена");
    },
  });
}

export function useRevokeAllSessions() {
  const invalidate = useSessionsInvalidation();
  return useMutation({
    mutationFn: (userId: string) => sessionClient.revokeAllForUser(userId),
    onSuccess: () => {
      invalidate();
      toast.success("Все сессии завершены");
    },
  });
}
