// Session DTO — mirrors the backend Session model (session_provider.py).
export interface SessionView {
  id: string;
  user_id: string;
  device_name: string | null;
  ip_address: string | null;
  created_at: string;
  last_activity: string;
}
