const request = async (path, init) => {
    const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...init });
    if (!res.ok)
        throw new Error(await res.text());
    return res.json();
};
export const api = {
    dashboard: () => request('/api/dashboard'),
    items: () => request('/api/items'),
    createItem: (data) => request('/api/items', { method: 'POST', body: JSON.stringify(data) }),
    deleteItem: (id) => request(`/api/items/${id}`, { method: 'DELETE' }),
    assignItem: (id, due_date) => request(`/api/items/${id}/assign`, { method: 'POST', body: JSON.stringify({ due_date }) }),
    holidays: () => request('/api/holidays'),
    testNotification: () => request('/api/notifications/test', { method: 'POST' }),
};
