import { useMemo, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { Leaf, Menu, X } from "lucide-react";
import { getInitials } from "./client/ClientEventUI.jsx";
import { ClientEventsProvider } from "./client/ClientEventsContext.jsx";
import "./ClientPage.css";

const NAV_ITEMS = [
  { to: "/client", label: "Home", end: true },
  { to: "/client/events", label: "Jelajahi Event" },
  { to: "/client/my-events", label: "Event Saya" },
  { to: "/client/profile", label: "Profil Saya" },
];

const PAGE_TITLES = {
  "/client": "Home",
  "/client/events": "Jelajahi Event",
  "/client/my-events": "Event Saya",
  "/client/profile": "Profil Saya",
};

export default function ClientPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const user = useMemo(() => {
    try {
      return JSON.parse(localStorage.getItem("javara_user") || "{}");
    } catch {
      return {};
    }
  }, []);

  const fullName = user.full_name || "Client JAVARA";
  const initials = getInitials(fullName);
  const pageTitle = PAGE_TITLES[location.pathname] || "Home";

  const logout = () => {
    localStorage.removeItem("javara_token");
    localStorage.removeItem("javara_user");
    navigate("/login");
  };

  return (
    <ClientEventsProvider>
      <div className="client-shell">
        <aside className={`client-sidebar ${mobileNavOpen ? "is-open" : ""}`}>
          <div className="client-brand">
            <span className="client-brand-mark">
              <Leaf size={20} aria-hidden="true" />
            </span>
            <div>
              <b>JAVARA</b>
              <small>CLIENT PORTAL</small>
            </div>
          </div>
          <nav className="client-nav" aria-label="Navigasi client">
            {NAV_ITEMS.map(({ to, label, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) => `client-nav-link ${isActive ? "active" : ""}`}
                onClick={() => setMobileNavOpen(false)}
              >
                {label}
              </NavLink>
            ))}
          </nav>
          <div className="client-sidebar-foot">
            <button type="button" className="client-nav-link client-logout" onClick={logout}>
              Keluar
            </button>
            <div className="client-sidebar-user">
              <span className="client-avatar">{initials}</span>
              <div>
                <strong>{fullName}</strong>
                <small>Client</small>
              </div>
            </div>
          </div>
        </aside>

        {mobileNavOpen && (
          <button
            type="button"
            className="client-nav-backdrop"
            aria-label="Tutup navigasi"
            onClick={() => setMobileNavOpen(false)}
          />
        )}

        <div className="client-main">
          <header className="client-header">
            <button
              type="button"
              className="client-menu-btn"
              aria-label="Buka navigasi"
              onClick={() => setMobileNavOpen((open) => !open)}
            >
              {mobileNavOpen ? <X size={20} aria-hidden="true" /> : <Menu size={20} aria-hidden="true" />}
            </button>
            <div className="client-header-left">
              <p className="client-breadcrumb">Client / {pageTitle}</p>
            </div>
            <NavLink to="/client/profile" className="client-profile-btn" aria-label="Buka Profil Saya">
              <span className="client-avatar">{initials}</span>
            </NavLink>
          </header>

          <main className="client-content">
            <Outlet context={{ user, fullName, initials }} />
          </main>
        </div>
      </div>
    </ClientEventsProvider>
  );
}
