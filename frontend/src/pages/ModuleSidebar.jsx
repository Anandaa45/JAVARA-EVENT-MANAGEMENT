
import { useEffect, useState } from "react";
import { NavLink, useLocation } from "react-router-dom";
import {
  CalendarDays,
  ChartNoAxesCombined,
  LayoutDashboard,
  Leaf,
  LogOut,
  Settings,
  Sparkles,
  Users,
  Menu,
  X,
} from "lucide-react";

import ThemeToggle from "../components/ThemeToggle.jsx";
import "./module-sidebar.css";
import "./module-interactions.css";

const items = [
  ["Dashboard", "/dashboard", LayoutDashboard],
  ["Events", "/events", CalendarDays],
  ["Participants", "/participants", Users],
  ["User Management", "/admin/users", Users],
  ["AI Content Studio", "/ai-content", Sparkles],
  ["Analytics & Reports", "/analytics", ChartNoAxesCombined],
  ["Settings", "/settings", Settings],
];

export default function ModuleSidebar() {
  const location = useLocation();

  return <SidebarNavigation key={location.pathname} />;
}

function SidebarNavigation() {
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    if (!menuOpen) return;

    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        setMenuOpen(false);
      }
    };

    const handleResize = () => {
      if (window.innerWidth > 760) {
        setMenuOpen(false);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("resize", handleResize);

    return () => {
      document.body.style.overflow = previousOverflow;
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("resize", handleResize);
    };
  }, [menuOpen]);

  const logout = () => {
    setMenuOpen(false);
    localStorage.removeItem("javara_token");
    localStorage.removeItem("javara_user");
  };

  return (
    <>
      <header className="module-mobile-header">
        <button
          type="button"
          className="module-mobile-menu"
          aria-label="Buka menu navigasi"
          aria-expanded={menuOpen}
          aria-controls="module-navigation"
          onClick={() => setMenuOpen(true)}
        >
          <Menu size={24} />
        </button>

        <NavLink
          to="/dashboard"
          className="module-mobile-brand"
        >
          <Leaf size={21} />
          <span>
            <b>JAVARA</b>
            <small>INDIGENOUS INDONESIA</small>
          </span>
        </NavLink>
      </header>

      {menuOpen && (
        <button
          type="button"
          className="module-mobile-overlay"
          aria-label="Tutup menu navigasi"
          onClick={() => setMenuOpen(false)}
        />
      )}

      <aside
        id="module-navigation"
        className={`module-sidebar ${menuOpen ? "is-open" : ""}`}
      >
        <button
          type="button"
          className="module-mobile-close"
          aria-label="Tutup menu"
          onClick={() => setMenuOpen(false)}
        >
          <X size={22} />
        </button>

        <NavLink
          to="/dashboard"
          className="module-side-brand"
          onClick={() => setMenuOpen(false)}
        >
          <span><Leaf size={20} /></span>
          <b>JAVARA</b>
          <small>INDIGENOUS INDONESIA</small>
        </NavLink>

        <div className="module-side-label">
          WORKSPACE
        </div>

        <nav aria-label="Workspace">
          {items.map(([label, href, Icon]) => (
            <NavLink
              key={href}
              to={href}
              className={({ isActive }) =>
                `module-side-link ${isActive ? "active" : ""}`
              }
              onClick={() => setMenuOpen(false)}
            >
              <Icon size={17} />
              {label}
            </NavLink>
          ))}
        </nav>

        <NavLink
          to="/login"
          onClick={logout}
          className="module-side-logout"
        >
          <LogOut size={17} />
          Logout
        </NavLink>
      </aside>

      <ThemeToggle className="theme-toggle-floating" />
    </>
  );
}
