import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import toast from "react-hot-toast";
import type { SearchRequest } from "@/shared/types";
import { userClient } from "@/entities/user/client";
import type {
  CreateUserRequest,
  UpdatePasswordPolicyRequest,
} from "@/entities/user/dto";

export const userKeys = {
  all: ["users"] as const,
  list: (req: SearchRequest) => ["users", "list", req] as const,
  detail: (id: string) => ["users", "detail", id] as const,
};

export function useUsersSearch(request: SearchRequest) {
  return useQuery({
    queryKey: userKeys.list(request),
    queryFn: () => userClient.search(request),
    placeholderData: (prev) => prev, // keep previous page while loading next
  });
}

export function useUser(id: string | null) {
  return useQuery({
    queryKey: userKeys.detail(id ?? "none"),
    queryFn: () => userClient.getById(id as string),
    enabled: !!id,
  });
}

function useUsersInvalidation() {
  const qc = useQueryClient();
  return () => qc.invalidateQueries({ queryKey: userKeys.all });
}

export function useCreateUser() {
  const invalidate = useUsersInvalidation();
  return useMutation({
    mutationFn: (req: CreateUserRequest) => userClient.create(req),
    onSuccess: () => {
      invalidate();
      toast.success("Пользователь создан");
    },
  });
}

export function useDeleteUser() {
  const invalidate = useUsersInvalidation();
  return useMutation({
    mutationFn: (id: string) => userClient.delete(id),
    onSuccess: () => {
      invalidate();
      toast.success("Пользователь удалён");
    },
  });
}

export function useSetUserBlocked() {
  const invalidate = useUsersInvalidation();
  return useMutation({
    mutationFn: ({ id, blocked }: { id: string; blocked: boolean }) =>
      blocked ? userClient.block(id) : userClient.unblock(id),
    onSuccess: (_data, { blocked }) => {
      invalidate();
      toast.success(blocked ? "Пользователь заблокирован" : "Пользователь разблокирован");
    },
  });
}

export function useUpdatePasswordPolicy() {
  const invalidate = useUsersInvalidation();
  return useMutation({
    mutationFn: ({
      id,
      policy,
    }: {
      id: string;
      policy: UpdatePasswordPolicyRequest;
    }) => userClient.updatePasswordPolicy(id, policy),
    onSuccess: () => {
      invalidate();
      toast.success("Парольная политика обновлена");
    },
  });
}
