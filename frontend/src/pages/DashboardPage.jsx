import { useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Activity, Bell, CalendarDays, ChartNoAxesCombined, ChevronDown, CircleHelp, ClipboardList, LayoutDashboard, Leaf, LogOut, Menu, Search, Settings, Sparkles, Users, X } from "lucide-react";
import "../styles/dashboard.css";
import "../styles/dashboard-parity.css";
import { apiUrl } from "../lib/api.js";
import ThemeToggle from "../components/ThemeToggle";

const demoEvents = [{ name: "Javara Cooking Class", date: "Dec 20, 2026", participants: 86, status: "Upcoming" }, { name: "Farm to Table Experience", date: "Dec 25, 2026", participants: 124, status: "Upcoming" }, { name: "Indonesian Food Festival", date: "Dec 30, 2026", participants: 210, status: "Planning" }, { name: "Heritage Ingredients Workshop", date: "Jan 08, 2027", participants: 52, status: "Draft" }];
const navItems = [{ label: "Dashboard", icon: LayoutDashboard, href: "/dashboard" }, { label: "Events", icon: CalendarDays, href: "/events" }, { label: "Participants", icon: Users, href: "/participants" }, { label: "User Management", icon: Users, href: "/admin/users" }, { label: "AI Content Studio", icon: Sparkles, href: "/ai-content" }, { label: "Analytics & Reports", icon: ChartNoAxesCombined, href: "/analytics" }, { label: "Settings", icon: Settings, href: "/settings" }];

export default function DashboardPage() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [events, setEvents] = useState(demoEvents);
  const [eventsLoading, setEventsLoading] = useState(true);
  const [eventsFromApi, setEventsFromApi] = useState(false);
  const [eventsError, setEventsError] = useState("");
  const [stats, setStats] = useState(null);
  const [chartMonths, setChartMonths] = useState(6);
  const [chartData, setChartData] = useState(null);
  const [chartsLoading, setChartsLoading] = useState(true);
  const [upcomingEvents, setUpcomingEvents] = useState([]);
  const [activities, setActivities] = useState([]);
  const filteredEvents = events.filter((event) =>
    `${event.name} ${event.date} ${event.status}`.toLowerCase().includes(searchTerm.toLowerCase())
  );

  useEffect(() => {
    const loadEvents = async () => {
      try {
        const response = await fetch(apiUrl("/api/events"));
        if (!response.ok) throw new Error("Backend events tidak merespons.");
        const payload = await response.json();
        const apiEvents = (payload.data || []).map((event) => ({
          ...event,
          date: new Date(event.event_date).toLocaleDateString("en-US", { month: "short", day: "2-digit", year: "numeric" }),
          participants: Number(event.participant_count) || 0,
          status: event.status.charAt(0).toUpperCase() + event.status.slice(1),
        }));
        setEvents(apiEvents);
        setEventsFromApi(true);
        setEventsError("");
      } catch {
        setEventsError("Backend belum tersedia; menampilkan DATA SIMULASI.");
      } finally {
        setEventsLoading(false);
      }
    };
    loadEvents();
    const interval = window.setInterval(loadEvents, 30000);
    return () => window.clearInterval(interval);
  }, []);

  useEffect(() => {
    Promise.all([
      fetch(apiUrl("/api/events?limit=2")).then((response) => response.json()),
      fetch(apiUrl("/api/activity")).then((response) => response.json()),
    ]).then(([eventPayload, activityPayload]) => {
      setUpcomingEvents(eventPayload.data || []);
      setActivities(activityPayload.data || []);
    }).catch(() => {
      setUpcomingEvents([]);
      setActivities([]);
    });
  }, []);

  useEffect(() => {
    let active = true;
    const loadDashboardStats = () => fetch(apiUrl("/api/stats/dashboard"))
      .then((response) => { if (!response.ok) throw new Error("Stats unavailable"); return response.json(); })
      .then((payload) => { if (active) setStats(payload.data); })
      .catch(() => { if (active) setStats(null); });
    loadDashboardStats();
    const interval = window.setInterval(loadDashboardStats, 30000);
    return () => { active = false; window.clearInterval(interval); };
  }, []);

  useEffect(() => {
    let active = true;
    const loadCharts = () => {
      setChartsLoading(true);
      fetch(apiUrl(`/api/stats/charts?months=${chartMonths}`))
        .then((response) => { if (!response.ok) throw new Error("Charts unavailable"); return response.json(); })
        .then((payload) => { if (active) setChartData(payload.data); })
        .catch(() => { if (active) setChartData(null); })
        .finally(() => { if (active) setChartsLoading(false); });
    };
    loadCharts();
    const interval = window.setInterval(loadCharts, 30000);
    return () => { active = false; window.clearInterval(interval); };
  }, [chartMonths]);

  const chartHistory = (chartData?.history || []).map((item) => ({
    ...item,
    month: new Date(`${item.month_start}T12:00:00`).toLocaleDateString("en-US", { month: "short", ...(chartMonths > 6 ? { year: "2-digit" } : {}) }),
  }));
  return <div className="dash-shell">
    <aside className={`dash-sidebar ${menuOpen ? "is-open" : ""}`}>
      <a className="dash-brand" href="/"><span className="dash-brand-mark"><Leaf size={21}/></span><span><b>JAVARA</b><small>INDIGENOUS INDONESIA</small></span></a>
      <div className="dash-nav-label">WORKSPACE</div><nav>{navItems.map(({ label, icon: Icon, href }) => <NavLink key={label} to={href} className={({ isActive }) => `dash-nav-item ${isActive ? "active" : ""}`} onClick={() => setMenuOpen(false)}><Icon size={18}/>{label}</NavLink>)}</nav>
      <div className="dash-sidebar-bottom"><div className="dash-help"><CircleHelp size={19}/><span>Need a hand?<small>Visit our help center</small></span></div><NavLink to="/login" onClick={() => { localStorage.removeItem("javara_token"); localStorage.removeItem("javara_user"); }} className="dash-nav-item"><LogOut size={18}/>Logout</NavLink></div>
    </aside>
    {menuOpen && <button className="dash-overlay" aria-label="Close menu" onClick={() => setMenuOpen(false)}/>}
    <main className="dash-main"><header className="dash-header"><button className="dash-menu-button" onClick={() => setMenuOpen(!menuOpen)} aria-label="Toggle menu">{menuOpen ? <X/> : <Menu/>}</button><div><div className="dash-breadcrumb">Workspace <span>/</span> Dashboard</div><h1>Welcome back, Admin</h1></div><div className="dash-header-tools"><ThemeToggle /><label className="dash-search"><Search size={17}/><input aria-label="Search dashboard" placeholder="Search events, participants..." value={searchTerm} onChange={(event) => setSearchTerm(event.target.value)}/></label><button className="dash-icon-button" aria-label="Notifications"><Bell size={19}/><i/></button><div className="dash-profile"><span className="dash-avatar">A</span><span><b>Admin</b><small>Administrator</small></span><ChevronDown size={15}/></div></div></header>
      <div className="dash-content"><div className="dash-page-heading"><h1>Welcome back, Admin</h1></div><div className="dash-notice"><span><Activity size={16}/> {stats && chartData ? "LIVE DATA · POSTGRESQL" : "CONNECTING TO DATABASE"}</span> Statistik dan grafik diperbarui otomatis setiap 30 detik.</div>
        <section className="dash-stats">{[{ label: "Total Events", value: stats ? stats.total_events : "—", delta: stats ? "LIVE DATA" : "DEMO DATA", icon: CalendarDays, tone: "green" }, { label: "Total Participants", value: stats ? stats.total_participants.toLocaleString() : "—", delta: stats ? "LIVE DATA" : "DEMO DATA", icon: Users, tone: "gold" }, { label: "Upcoming Events", value: stats ? String(stats.upcoming_events).padStart(2, "0") : "—", delta: stats ? "LIVE DATA" : "DEMO DATA", icon: ClipboardList, tone: "blue" }, { label: "Attendance Rate", value: stats ? `${stats.attendance_rate}%` : "—", delta: stats ? "LIVE DATA" : "DEMO DATA", icon: ChartNoAxesCombined, tone: "purple" }].map(({ label, value, delta, icon: Icon, tone }) => <article className="dash-stat" key={label}><div className={`dash-stat-icon ${tone}`}><Icon size={19}/></div><span className="dash-stat-label">{label}</span><strong>{value}</strong><small><em>{delta}</em> <span>{stats ? "from PostgreSQL" : "waiting for backend"}</span></small></article>)}</section>
        <section className="dash-grid dash-charts"><article className="dash-panel dash-chart-main"><div className="dash-panel-heading"><div><h2>Participant Overview</h2><p>Target, registrations and actual attendance</p></div><select className="dash-select" aria-label="Chart date range" value={chartMonths} onChange={(event) => setChartMonths(Number(event.target.value))}><option value={6}>Last 6 months</option><option value={12}>Last 12 months</option><option value={24}>Last 24 months</option></select></div><div className="dash-legend"><span><i className="legend-target"/>Target Participants</span><span><i className="legend-registered"/>Registered Participants</span><span><i className="legend-attendance"/>Actual Attendance</span></div><div className="dash-chart">{chartHistory.length ? <ResponsiveContainer width="100%" height="100%"><AreaChart data={chartHistory} margin={{ top: 10, right: 8, left: -18, bottom: 0 }}><defs><linearGradient id="targetFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#d9b56d" stopOpacity={0.16}/><stop offset="100%" stopColor="#d9b56d" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#edf0eb" vertical={false}/><XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fill: "#89918a", fontSize: 11 }}/><YAxis axisLine={false} tickLine={false} tick={{ fill: "#89918a", fontSize: 11 }}/><Tooltip/><Area type="monotone" dataKey="target" name="Target Participants" stroke="#d2aa5c" strokeDasharray="5 4" fill="url(#targetFill)" strokeWidth={2}/><Area type="monotone" dataKey="registered" name="Registered Participants" stroke="#426c35" fill="#426c35" fillOpacity={0.08} strokeWidth={2.5}/><Area type="monotone" dataKey="attendance" name="Actual Attendance" stroke="#7396c8" fill="#7396c8" fillOpacity={0.06} strokeWidth={2.5}/></AreaChart></ResponsiveContainer> : <div className="dash-chart-message">{chartsLoading ? "Memuat data peserta..." : "Data grafik belum tersedia."}</div>}</div></article>
          <article className="dash-panel"><div className="dash-panel-heading"><div><h2>Registration Growth</h2><p>New registrations per month</p></div><button className="dash-more" aria-label="Registration chart uses selected date range">•••</button></div><div className="dash-growth-total"><strong>{chartData ? chartData.total.toLocaleString() : "—"}</strong><span>registrations · {chartMonths} months</span><em>{chartData?.growth == null ? "—" : `${chartData.growth > 0 ? "+" : ""}${chartData.growth}%`}</em></div><div className="dash-chart dash-chart-small">{chartHistory.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={chartHistory} margin={{ top: 8, right: 0, left: -28, bottom: 0 }}><CartesianGrid stroke="#edf0eb" vertical={false}/><XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fill: "#89918a", fontSize: 10 }}/><YAxis axisLine={false} tickLine={false} tick={{ fill: "#89918a", fontSize: 10 }}/><Tooltip/><Bar dataKey="registered" name="New registrations" fill="#426c35" radius={[5,5,0,0]} barSize={20}/></BarChart></ResponsiveContainer> : <div className="dash-chart-message">{chartsLoading ? "Memuat pendaftaran..." : "Data grafik belum tersedia."}</div>}</div></article></section>
        <section className="dash-grid dash-lower"><article className="dash-panel"><div className="dash-panel-heading"><div><h2>Event Management</h2><p>Latest events across your workspace</p></div><button className="dash-text-button">View all →</button></div>{eventsError ? <div className="dash-data-source warning">{eventsError}</div> : <div className="dash-data-source">{eventsLoading ? "Memuat event dari backend..." : eventsFromApi ? "LIVE DATA · PostgreSQL" : "DATA SIMULASI"}</div>}<div className="dash-pipeline"><div><span className="pipe-dot green-dot"/><b>12</b><small>Published</small></div><div><span className="pipe-dot gold-dot"/><b>06</b><small>Planning</small></div><div><span className="pipe-dot blue-dot"/><b>04</b><small>Draft</small></div><div><span className="pipe-dot muted-dot"/><b>02</b><small>Completed</small></div></div><div className="dash-table-wrap"><table className="dash-table"><thead><tr><th>EVENT NAME</th><th>DATE</th><th>PARTICIPANTS</th><th>STATUS</th></tr></thead><tbody>{filteredEvents.length ? filteredEvents.map(event => <tr key={event.id || event.name}><td><b>{event.name}</b></td><td>{event.date}</td><td>{event.participants}</td><td><span className={`dash-status ${event.status.toLowerCase()}`}>{event.status}</span></td></tr>) : <tr><td className="dash-empty" colSpan="4">No events match “{searchTerm}”.</td></tr>}</tbody></table></div></article>
          <div className="dash-stack"><article className="dash-panel"><div className="dash-panel-heading"><div><h2>Upcoming Events</h2><p>Coming up next · PostgreSQL</p></div><button className="dash-more">•••</button></div>{upcomingEvents.length ? upcomingEvents.map((event) => { const date = new Date(event.event_date); return <div className="dash-upcoming" key={event.id}><span className="upcoming-date"><b>{date.getDate()}</b><small>{date.toLocaleString("en-US", { month: "short" }).toUpperCase()}</small></span><span><b>{event.name}</b><small>{event.location || "Location pending"} · Capacity {event.capacity}</small></span><span className="upcoming-count"><Users size={14}/>0</span></div>; }) : <div className="dash-empty dash-panel-empty">Belum ada event upcoming.</div>}</article>
            <article className="dash-panel"><div className="dash-panel-heading"><div><h2>Recent Activities</h2><p>Latest workspace updates · PostgreSQL</p></div></div>{activities.length ? activities.slice(0, 2).map((activity) => <div className="dash-activity" key={`${activity.type}-${activity.created_at}`}><span className={`activity-icon ${activity.type === "event" ? "gold-activity" : ""}`}>{activity.type === "event" ? <CalendarDays size={15}/> : <Users size={15}/>}</span><span><b>{activity.type === "event" ? "Event updated" : "Participant registered"}</b><small>{activity.title} · {activity.subtitle}</small></span></div>) : <div className="dash-empty dash-panel-empty">Belum ada aktivitas.</div>}</article></div></section>
        <section className="dash-panel dash-ai"><div className="dash-ai-icon"><Sparkles size={21}/></div><div className="dash-ai-copy"><span className="dash-kicker">AI CONTENT STUDIO · PREVIEW</span><h2>Promotional Content Overview</h2><p>Ringkasan contoh konten untuk pratinjau antarmuka.</p></div><div className="dash-ai-metrics"><div><b>36</b><small>Total created</small></div><div><b>08</b><small>Drafts</small></div></div><div className="dash-ai-recent"><span className="ai-file"><ClipboardList size={17}/></span><span><b>Festival year-end campaign</b><small>Social caption · <em>Ready for review</em></small></span><span className="dash-status draft">Draft</span></div></section>
        <footer className="dash-footer">© 2026 JAVARA Event Management <span>Dashboard preview · DATA SIMULASI</span></footer>
      </div></main>
  </div>;
}
