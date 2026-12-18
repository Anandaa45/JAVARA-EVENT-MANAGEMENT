/* eslint-disable react-refresh/only-export-components */
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { API_BASE_URL } from "../../lib/api.js";

const ClientEventsContext = createContext(null);

export function ClientEventsProvider({ children }) {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchEvents = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/events?limit=100&status=published`);
      const payload = await res.json();
      if (!res.ok) throw new Error(payload?.message || "Event gagal diambil.");
      setEvents(Array.isArray(payload.data) ? payload.data : []);
      setError("");
    } catch {
      setEvents([]);
      setError("Data event belum dapat dimuat. Periksa koneksi atau hubungi administrator.");
    } finally {
      setLoading(false);
    }
  }, []);

  const reload = useCallback(async () => {
    setLoading(true);
    setError("");
    await fetchEvents();
  }, [fetchEvents]);

  // Initial load: setLoading(true) is already the initial state, so the effect
  // does not call setState synchronously before the fetch resolves.
  useEffect(() => {
    const timer = window.setTimeout(fetchEvents, 0);
    return () => window.clearTimeout(timer);
  }, [fetchEvents]);

  // Endpoint publik diminta dengan status=published; filter ini menjadi lapisan
  // pertahanan tambahan agar event nonpublik tidak pernah dirender pada client.
  const value = useMemo(
    () => ({
      events: events.filter((event) => event.status === "published"),
      loading,
      error,
      reload,
    }),
    [events, loading, error, reload]
  );

  return <ClientEventsContext.Provider value={value}>{children}</ClientEventsContext.Provider>;
}

export function useClientEvents() {
  const context = useContext(ClientEventsContext);
  if (!context) throw new Error("useClientEvents harus dipakai di dalam ClientEventsProvider.");
  return context;
}
