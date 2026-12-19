/* eslint-disable react-refresh/only-export-components */
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { API_BASE_URL } from "../../lib/api.js";

const ClientEventsContext = createContext(null);
const authHeaders = () => ({ Authorization: `Bearer ${localStorage.getItem("javara_token") || ""}` });

export function ClientEventsProvider({ children }) {
  const [events, setEvents] = useState([]);
  const [myEvents, setMyEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const fetchEvents = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/events?limit=100&status=published`);
      const payload = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(payload?.message || "Event gagal diambil.");
      setEvents(Array.isArray(payload.data) ? payload.data : []);
      setError("");
      const registrations = await fetch(`${API_BASE_URL}/api/participants/mine`, { headers: authHeaders() }).catch(() => null);
      if (registrations?.ok) {
        const registrationPayload = await registrations.json();
        setMyEvents(Array.isArray(registrationPayload.data) ? registrationPayload.data : []);
      }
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

  const registerEvent = useCallback(async (eventId) => {
    const response = await fetch(`${API_BASE_URL}/api/events/${eventId}/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: "{}",
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.message || "Pendaftaran event gagal.");
    await fetchEvents();
  }, [fetchEvents]);

  const recommendProducts = useCallback(async (event) => {
    const response = await fetch(`${API_BASE_URL}/api/recommendations/products`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ name: event.name, description: event.description, event_id: event.id }),
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.message || payload.error?.message || "Rekomendasi produk gagal dimuat.");
    return payload.items || [];
  }, []);

  // Initial load: setLoading(true) is already the initial state, so the effect
  // does not call setState synchronously before the fetch resolves.
  useEffect(() => {
    const timer = window.setTimeout(fetchEvents, 0);
    const interval = window.setInterval(fetchEvents, 20000);
    return () => { window.clearTimeout(timer); window.clearInterval(interval); };
  }, [fetchEvents]);

  // Endpoint publik diminta dengan status=published; filter ini menjadi lapisan
  // pertahanan tambahan agar event nonpublik tidak pernah dirender pada client.
  const value = useMemo(
    () => ({
      events: events.filter((event) => event.status === "published"),
      myEvents,
      loading,
      error,
      reload,
      registerEvent,
      recommendProducts,
    }),
    [events, myEvents, loading, error, reload, registerEvent, recommendProducts]
  );

  return <ClientEventsContext.Provider value={value}>{children}</ClientEventsContext.Provider>;
}

export function useClientEvents() {
  const context = useContext(ClientEventsContext);
  if (!context) throw new Error("useClientEvents harus dipakai di dalam ClientEventsProvider.");
  return context;
}
