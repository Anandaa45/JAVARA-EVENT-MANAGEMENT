import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ModuleSidebar from "./ModuleSidebar.jsx";
import "./ModulePage.css";

export default function EventsPage() {
  const [events, setEvents] = useState([]); const [search, setSearch] = useState(""); const [loading, setLoading] = useState(true);
  useEffect(() => { fetch("http://localhost:5000/api/events?limit=100").then((r) => r.json()).then((p) => setEvents(p.data || [])).catch(() => setEvents([])).finally(() => setLoading(false)); }, []);
  const filtered = events.filter((event) => `${event.name} ${event.location || ""}`.toLowerCase().includes(search.toLowerCase()));
  return <div className="module-page"><ModuleSidebar/><div className="module-main"><header className="module-header"><Link className="module-brand" to="/dashboard">JAVARA</Link><Link to="/dashboard">← Dashboard</Link></header><main className="module-content"><div className="module-heading"><div><h1>Events Management</h1><p>Kelola event yang tersimpan di PostgreSQL.</p></div><span className="module-demo">DATA LIVE · DATABASE</span></div><section className="module-card"><div className="module-toolbar"><input className="module-input" placeholder="Cari event atau lokasi..." value={search} onChange={(e) => setSearch(e.target.value)}/><button className="module-button" type="button">+ New Event</button></div>{loading ? <div className="module-empty">Memuat event...</div> : <div className="module-table-wrap"><table className="module-table"><thead><tr><th>NAME</th><th>DATE</th><th>LOCATION</th><th>CAPACITY</th><th>STATUS</th></tr></thead><tbody>{filtered.map((event) => <tr key={event.id}><td><strong>{event.name}</strong></td><td>{new Date(event.event_date).toLocaleDateString("id-ID")}</td><td>{event.location || "-"}</td><td>{event.capacity}</td><td><span className={`module-status ${event.status}`}>{event.status}</span></td></tr>)}</tbody></table>{!filtered.length && <div className="module-empty">Belum ada event yang cocok.</div>}</div>}</section></main></div></div>;
}
