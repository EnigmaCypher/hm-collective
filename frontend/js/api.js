// Talks to the Python backend. Every request goes to /api/... on the same server.

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export async function api(path, { method = 'GET', body } = {}) {
  const options = { method, headers: { Accept: 'application/json' }, credentials: 'same-origin' };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }

  let res;
  try {
    res = await fetch(`/api${path}`, options);
  } catch {
    throw new ApiError('Could not reach the server. Make sure it is running.', 0);
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401) session.set(null);
    throw new ApiError(data.error || `Request failed (${res.status}).`, res.status);
  }
  return data;
}

// The signed-in user. The real session lives in an HttpOnly cookie set by the server;
// we only cache the public profile so the header can render instantly.
const USER_KEY = 'hmc:user';

export const session = {
  get user() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY));
    } catch {
      return null;
    }
  },

  set(user) {
    const before = localStorage.getItem(USER_KEY);
    if (user) localStorage.setItem(USER_KEY, JSON.stringify(user));
    else localStorage.removeItem(USER_KEY);
    if (before !== localStorage.getItem(USER_KEY)) {
      window.dispatchEvent(new CustomEvent('session:change', { detail: user }));
    }
  },

  async refresh() {
    try {
      const { user } = await api('/auth/me');
      this.set(user);
      return user;
    } catch {
      return this.user;
    }
  },

  async login(email, password) {
    const { user } = await api('/auth/login', { method: 'POST', body: { email, password } });
    this.set(user);
    return user;
  },

  async register(name, email, password) {
    const { user } = await api('/auth/register', { method: 'POST', body: { name, email, password } });
    this.set(user);
    return user;
  },

  async logout() {
    try {
      await api('/auth/logout', { method: 'POST', body: {} });
    } finally {
      this.set(null);
    }
  },
};
