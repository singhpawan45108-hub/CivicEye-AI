/**
 * Global app context: auth session, live socket, toast queue, notifications.
 * Keeps every page free of boilerplate.
 */
import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { io } from 'socket.io-client';
import { api, getToken, setToken } from './api.js';

const Ctx = createContext(null);

export function AppProvider({ children }) {
  const [user, setUser] = useState(null);
  const [booting, setBooting] = useState(true);
  const [socket, setSocket] = useState(null);
  const [toasts, setToasts] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [unread, setUnread] = useState(0);
  const [aiStatus, setAiStatus] = useState({ available: null });
  const socketRef = useRef(null);

  const toast = useCallback((title, body = '', tone = 'info', ms = 4200) => {
    const id = `${Date.now()}-${Math.random()}`;
    setToasts((t) => [...t.slice(-3), { id, title, body, tone }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), ms);
  }, []);

  const refreshNotifications = useCallback(async () => {
    if (!getToken()) return;
    try {
      const r = await api.notifications();
      setNotifications(r.data);
      setUnread(r.unread);
    } catch { /* offline */ }
  }, []);

  const applySession = useCallback((token, u) => {
    setToken(token);
    setUser(u);
    if (socketRef.current) socketRef.current.disconnect();
    const s = io('/', { path: '/socket.io', auth: { token }, transports: ['websocket', 'polling'] });
    s.on('notification', (n) => {
      setUnread((c) => c + 1);
      setNotifications((list) => [n, ...list].slice(0, 50));
      toast(n.title, n.body, n.type === 'duplicate_detected' ? 'warn' : 'info');
    });
    s.on('status_update', (d) => {
      if (d?.complaint?.citizen_id === u.id) {
        toast(`${d.complaint.display_id} → ${d.complaint.status}`, d.remark || '', 'ok');
      }
    });
    s.on('new_complaint', (c) => {
      if (u.role === 'officer' && c.department === u.department) {
        toast('New complaint in your queue', `${c.display_id} · ${c.priority_level} priority`, 'warn');
      }
    });
    s.on('connect', () => setAiStatus((a) => ({ ...a, socket: true })));
    s.on('disconnect', () => setAiStatus((a) => ({ ...a, socket: false })));
    socketRef.current = s;
    setSocket(s);
  }, [toast]);

  const login = useCallback(async (email, password) => {
    const r = await api.login(email, password);
    applySession(r.token, r.user);
    return r.user;
  }, [applySession]);

  const register = useCallback(async (payload) => {
    const r = await api.register(payload);
    applySession(r.token, r.user);
    return r.user;
  }, [applySession]);

  const logout = useCallback(() => {
    setToken(null);
    socketRef.current?.disconnect();
    socketRef.current = null;
    setSocket(null);
    setUser(null);
    setNotifications([]);
    setUnread(0);
  }, []);

  // boot: restore session
  useEffect(() => {
    (async () => {
      if (getToken()) {
        try {
          const r = await api.me();
          applySession(getToken(), r.user);
        } catch { setToken(null); }
      }
      setBooting(false);
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // AI engine heartbeat
  useEffect(() => {
    let alive = true;
    const poll = async () => {
      try {
        const r = await api.aiHealth();
        if (alive) setAiStatus((a) => ({ ...a, ...r.engine }));
      } catch { if (alive) setAiStatus((a) => ({ ...a, available: false })); }
    };
    poll();
    const t = setInterval(poll, 20000);
    return () => { alive = false; clearInterval(t); };
  }, []);

  useEffect(() => {
    if (!user) return;
    refreshNotifications();
    const t = setInterval(refreshNotifications, 30000);
    return () => clearInterval(t);
  }, [user, refreshNotifications]);

  const value = useMemo(() => ({
    user, socket, booting, login, register, logout,
    toast, toasts, aiStatus,
    notifications, unread, refreshNotifications,
    markAllRead: async () => { await api.markRead(null); setUnread(0); setNotifications((l) => l.map((n) => ({ ...n, read: true }))); },
  }), [user, socket, booting, login, register, logout, toast, toasts, aiStatus, notifications, unread, refreshNotifications]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export const useApp = () => {
  const v = useContext(Ctx);
  if (!v) throw new Error('useApp outside AppProvider');
  return v;
};
