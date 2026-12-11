export type ItemType = 'pending' | 'idea' | 'event'
export interface Item {
  id: number; title: string; description?: string | null; kind: ItemType
  due_date?: string | null; expiration_date?: string | null; created_at: string
}
export interface Holiday {
  id: number; date: string; name: string; scope: string; is_local: boolean
  bridge_days: number; bridge_label?: string | null
}
export interface MemoryEvent extends Holiday {
  days_until: number; assigned_items: Item[]
}
export interface Dashboard { memory: MemoryEvent[]; pending: Item[]; ideas: Item[]; events: Item[] }
export interface Session { enabled: boolean; user: string | null }
export class UnauthorizedError extends Error {}
const request = async <T>(path: string, init?: RequestInit): Promise<T> => {
  const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...init })
  if (res.status === 401) throw new UnauthorizedError()
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}
export const api = {
  session: () => request<Session>('/api/auth/me'),
  logout: () => request<{ redirect: string | null }>('/api/auth/logout', { method: 'POST' }),
  dashboard: () => request<Dashboard>('/api/dashboard'),
  items: () => request<Item[]>('/api/items'),
  createItem: (data: Partial<Item>) => request<Item>('/api/items', { method: 'POST', body: JSON.stringify(data) }),
  deleteItem: (id: number) => request<void>(`/api/items/${id}`, { method: 'DELETE' }),
  assignItem: (id: number, due_date: string) => request<Item>(`/api/items/${id}/assign`, { method: 'POST', body: JSON.stringify({ due_date }) }),
  holidays: () => request<Holiday[]>('/api/holidays'),
  testNotification: () => request<{ message: string }>('/api/notifications/test', { method: 'POST' }),
}
