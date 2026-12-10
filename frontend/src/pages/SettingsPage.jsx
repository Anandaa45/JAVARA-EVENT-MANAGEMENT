import { Link } from "react-router-dom";
import ModuleSidebar from "./ModuleSidebar.jsx";
import "./ModulePage.css";
export default function SettingsPage() { return <div className="module-page"><ModuleSidebar/><div className="module-main"><header className="module-header"><Link className="module-brand" to="/dashboard">JAVARA</Link><Link to="/dashboard">← Dashboard</Link></header><main className="module-content"><div className="module-heading"><div><h1>Settings</h1><p>Pengaturan workspace JAVARA.</p></div><span className="module-demo">WORKSPACE SETTINGS</span></div><section className="module-card"><h2>Profile & Workspace</h2><p className="module-copy" style={{marginTop:8}}>Pengaturan profil dan preferensi workspace akan tersedia pada tahap berikutnya.</p></section></main></div></div>; }
