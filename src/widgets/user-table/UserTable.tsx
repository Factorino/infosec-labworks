import { useState } from "react";
import {
  KeyRound,
  Lock,
  Monitor,
  ShieldCheck,
  Trash2,
  Unlock,
  UserPlus,
  Users,
} from "lucide-react";
import { useTableQuery } from "@/shared/lib";
import {
  Column,
  DataTable,
  Modal,
  PageHeader,
  Pagination,
  SearchBar,
} from "@/shared/ui";
import { useAuthStore } from "@/entities/auth/controller";
import { UserStatus, type UserFullView } from "@/entities/user/dto";
import {
  isAdmin,
  roleLabel,
  statusBadgeClass,
  statusLabel,
} from "@/entities/user/lib";
import { useUsersSearch } from "@/entities/user/controller";
import { CreateUserModal } from "@/features/users/create-user/CreateUserModal";
import { ChangeUserPasswordModal } from "@/features/users/change-user-password/ChangeUserPasswordModal";
import { UpdatePolicyModal } from "@/features/users/update-policy/UpdatePolicyModal";
import { DeleteUserDialog } from "@/features/users/delete-user/DeleteUserDialog";
import { ToggleBlockDialog } from "@/features/users/toggle-block/ToggleBlockDialog";
import { SessionsPanel } from "@/widgets/sessions-panel/SessionsPanel";

function PolicyCell({ user }: { user: UserFullView }) {
  const p = user.password_policy;
  return (
    <div className="flex flex-wrap gap-1">
      <span className="badge-gray">мин. {p.min_length}</span>
      <span className="badge-gray">
        {p.expires_months === 0 ? "бессрочно" : `${p.expires_months} мес.`}
      </span>
      {p.restrictions_enabled && <span className="badge-indigo">ограничения</span>}
    </div>
  );
}

export function UserTable() {
  const me = useAuthStore((s) => s.user);
  const q = useTableQuery();
  const { data, isLoading, isFetching } = useUsersSearch(q.build("username"));

  const [createOpen, setCreateOpen] = useState(false);
  const [pwUser, setPwUser] = useState<UserFullView | null>(null);
  const [policyUser, setPolicyUser] = useState<UserFullView | null>(null);
  const [deleteUser, setDeleteUser] = useState<UserFullView | null>(null);
  const [blockUser, setBlockUser] = useState<UserFullView | null>(null);
  const [sessionsUser, setSessionsUser] = useState<UserFullView | null>(null);

  // Destructive / policy actions are forbidden by the backend on self and on
  // other admins — disable them up front for a clean UX.
  const isProtected = (u: UserFullView) =>
    u.id === me?.id || isAdmin(u);

  const columns: Column<UserFullView>[] = [
    {
      key: "username",
      title: "Логин",
      sortable: true,
      render: (u) => (
        <span className="font-mono font-medium">{u.username}</span>
      ),
    },
    {
      key: "role",
      title: "Роль",
      sortable: true,
      render: (u) => (
        <span className={isAdmin(u) ? "badge-indigo" : "badge-gray"}>
          {roleLabel(u.role)}
        </span>
      ),
    },
    {
      key: "status",
      title: "Статус",
      sortable: true,
      render: (u) => (
        <span className={statusBadgeClass[u.status]}>{statusLabel[u.status]}</span>
      ),
    },
    {
      key: "policy",
      title: "Парольная политика",
      render: (u) => <PolicyCell user={u} />,
    },
    {
      key: "actions",
      title: "",
      headerClassName: "w-px",
      className: "text-right",
      render: (u) => {
        const protectedRow = isProtected(u);
        const blocked = u.status === UserStatus.BLOCKED;
        return (
          <div className="flex justify-end gap-0.5">
            <button
              onClick={() => setSessionsUser(u)}
              className="btn-ghost btn-icon btn-sm"
              title="Сессии пользователя"
            >
              <Monitor className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setPwUser(u)}
              disabled={protectedRow}
              className="btn-ghost btn-icon btn-sm disabled:opacity-30"
              title="Сменить пароль"
            >
              <KeyRound className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setPolicyUser(u)}
              disabled={protectedRow}
              className="btn-ghost btn-icon btn-sm disabled:opacity-30"
              title="Парольная политика"
            >
              <ShieldCheck className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setBlockUser(u)}
              disabled={protectedRow}
              className={`btn-ghost btn-icon btn-sm disabled:opacity-30 ${blocked ? "text-emerald-500" : ""}`}
              title={blocked ? "Разблокировать" : "Заблокировать"}
            >
              {blocked ? (
                <Unlock className="w-3.5 h-3.5" />
              ) : (
                <Lock className="w-3.5 h-3.5" />
              )}
            </button>
            <button
              onClick={() => setDeleteUser(u)}
              disabled={protectedRow}
              className="btn-ghost btn-icon btn-sm text-red-500 disabled:opacity-30"
              title="Удалить"
            >
              <Trash2 className="w-3.5 h-3.5" />
            </button>
          </div>
        );
      },
    },
  ];

  return (
    <div>
      <PageHeader
        title="Пользователи"
        description="Учётные записи, парольные политики и сессии"
        icon={<Users className="w-5 h-5" />}
        actions={
          <button onClick={() => setCreateOpen(true)} className="btn-primary">
            <UserPlus className="w-4 h-4" />
            Создать
          </button>
        }
      />

      <div className="card overflow-hidden">
        <div className="p-4 border-b border-border-light dark:border-border-dark">
          <SearchBar
            value={q.search}
            onChange={q.setSearch}
            placeholder="Поиск по логину..."
            className="max-w-sm"
          />
        </div>

        <DataTable
          columns={columns}
          data={data?.data ?? []}
          keyField="id"
          sort={q.sort}
          onSort={q.toggleSort}
          isLoading={isLoading || (isFetching && !data)}
          emptyText="Пользователи не найдены"
        />

        {data && (
          <Pagination
            meta={data.meta}
            onPageChange={q.setPage}
            onPageSizeChange={q.setPageSize}
          />
        )}
      </div>

      {/* Modals & dialogs */}
      <CreateUserModal open={createOpen} onClose={() => setCreateOpen(false)} />
      <ChangeUserPasswordModal
        open={!!pwUser}
        user={pwUser}
        onClose={() => setPwUser(null)}
      />
      <UpdatePolicyModal
        open={!!policyUser}
        user={policyUser}
        onClose={() => setPolicyUser(null)}
      />
      <DeleteUserDialog user={deleteUser} onClose={() => setDeleteUser(null)} />
      <ToggleBlockDialog user={blockUser} onClose={() => setBlockUser(null)} />

      <Modal
        open={!!sessionsUser}
        onClose={() => setSessionsUser(null)}
        title="Сессии пользователя"
        description={sessionsUser ? sessionsUser.username : undefined}
        size="md"
      >
        {sessionsUser && (
          <SessionsPanel userId={sessionsUser.id} isOwn={sessionsUser.id === me?.id} />
        )}
      </Modal>
    </div>
  );
}
