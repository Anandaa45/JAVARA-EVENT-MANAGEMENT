import { NavLink } from "react-router-dom";
import { CalendarDays, ChartNoAxesCombined, LayoutDashboard, Leaf, LogOut, Settings, Sparkles, Users } from "lucide-react";
import "./module-sidebar.css";
import "./module-interactions.css";

const items = [["Dashboard", "/dashboard", LayoutDashboard], ["Events", "/events", CalendarDays], ["Participants", "/participants", Users], ["AI Content Studio", "/ai-content", Sparkles], ["Analytics & Reports", "/analytics", ChartNoAxesCombined], ["Settings", "/settings", Settings]];

export default function ModuleSidebar() {
  return <aside className="module-sidebar"><NavLink to="/dashboard" className="module-side-brand"><span><Leaf size={20}/></span><b>JAVARA</b><small>INDIGENOUS INDONESIA</small></NavLink><div className="module-side-label">WORKSPACE</div><nav>{items.map(([label, href, Icon]) => <NavLink key={href} to={href} className={({isActive}) => `module-side-link ${isActive ? "active" : ""}`}><Icon size={17}/>{label}</NavLink>)}</nav><NavLink to="/login" className="module-side-logout"><LogOut size={17}/>Logout</NavLink></aside>;
}
