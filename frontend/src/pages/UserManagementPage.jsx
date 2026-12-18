import { useCallback, useEffect, useMemo, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { CalendarDays, ChartNoAxesCombined, Eye, Leaf, LogOut, Pencil, Plus, Settings, Sparkles, Trash2, Users, X } from "lucide-react";
import { apiUrl } from "../lib/api.js";
import "./UserManagementPage.css";

const items = [["Dashboard", "/dashboard", CalendarDays], ["Events", "/events", CalendarDays], ["Participants", "/participants", Users], ["User Management", "/admin/users", Users], ["AI Content Studio", "/ai-content", Sparkles], ["Analytics & Reports", "/analytics", ChartNoAxesCombined], ["Settings", "/settings", Settings]];
const blankForm = { full_name: "", email: "", password: "", role: "user" };

function initial(name = "") { return name.trim().charAt(0).toUpperCase() || "?"; }

export default function UserManagementPage() {
  const [users, setUsers] = useState([]);
  const currentUser = JSON.parse(localStorage.getItem("javara_user") || "{}");
  const currentIsAdmin = currentUser.role === "admin";
  const [loading, setLoading] = useState(currentIsAdmin);
  const [notice, setNotice] = useState("");
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState(blankForm);
  const [saving, setSaving] = useState(false);
  const navigate = useNavigate();
  const token = localStorage.getItem("javara_token");

  const request = useCallback(async (path, options = {}) => {
    const response = await fetch(apiUrl(path), { ...options, headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}`, ...options.headers } });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.message || payload.errors?.join(" ") || "Permintaan gagal diproses.");
    return payload;
  }, [token]);
  const loadUsers = useCallback(async () => {
    try { const payload = await request("/api/users"); setUsers(payload.data || []); }
    catch (error) { setNotice(error.message); }
    finally { setLoading(false); }
  }, [request, setLoading, setNotice, setUsers]);
  useEffect(() => {
    const timer = window.setTimeout(() => { if (currentIsAdmin) loadUsers(); }, 0);
    return () => window.clearTimeout(timer);
  }, [currentIsAdmin, loadUsers]);
  const selected = useMemo(() => modal?.user, [modal]);
  const openModal = (type, user) => { setForm(user ? { full_name: user.full_name, email: user.email, password: "", role: user.role } : blankForm); setModal({ type, user }); setNotice(""); };
  const closeModal = () => { if (!saving) setModal(null); };
  const save = async (event) => {
    event.preventDefault(); setSaving(true);
    try {
      const isEdit = modal.type === "edit";
      await request(isEdit ? `/api/users/${selected.id}` : "/api/users", { method: isEdit ? "PUT" : "POST", body: JSON.stringify(form) });
      setModal(null); setNotice(isEdit ? "Pengguna berhasil diperbarui." : "Pengguna berhasil ditambahkan."); await loadUsers();
    } catch (error) { setNotice(error.message); } finally { setSaving(false); }
  };
  const remove = async () => {
    setSaving(true);
    try { await request(`/api/users/${selected.id}`, { method: "DELETE" }); setModal(null); setNotice("Pengguna berhasil dihapus."); await loadUsers(); }
    catch (error) { setNotice(error.message); } finally { setSaving(false); }
  };
  const logout = () => { localStorage.removeItem("javara_token"); localStorage.removeItem("javara_user"); navigate("/login"); };

  return <div className="users-shell">
    <aside className="users-sidebar"><NavLink to="/dashboard" className="users-brand"><Leaf size={21}/><span><b>JAVARA</b><small>INDIGENOUS INDONESIA</small></span></NavLink><span className="users-nav-label">WORKSPACE</span><nav>{items.map(([label, href, Icon]) => <NavLink key={href} to={href} className={({ isActive }) => `users-nav-link ${isActive ? "active" : ""}`}><Icon size={18}/>{label}</NavLink>)}</nav><button className="users-logout" onClick={logout}><LogOut size={18}/>Logout</button></aside>
    <main className="users-main"><header className="users-topbar"><span>Workspace <b>/</b> User Management</span><div><i>{initial(currentUser.full_name)}</i><strong>{currentUser.full_name || "Admin"}</strong></div></header><section className="users-content"><div className="users-title"><div><p>ADMINISTRATION</p><h1>User Management</h1><span>Kelola akun pengguna yang terdaftar di sistem JAVARA.</span></div>{currentIsAdmin && <button className="users-primary" onClick={() => openModal("create")}><Plus size={18}/>Add User</button>}</div>
      {notice && <div className="users-notice" role="status">{notice}<button onClick={() => setNotice("")} aria-label="Tutup pesan"><X size={15}/></button></div>}
      <section className="users-card"><div className="users-card-heading"><div><h2>Registered Users</h2><p>{loading ? "Memuat pengguna..." : `${users.length} akun terdaftar`}</p></div><span className="users-live">LIVE DATA</span></div><div className="users-table-wrap"><table><thead><tr><th>NO</th><th>USER</th><th>EMAIL</th><th>ROLE</th><th>JOINED</th><th>ACTION</th></tr></thead><tbody>{loading ? <tr><td colSpan="6" className="users-empty">Memuat data pengguna…</td></tr> : users.length ? users.map((user, index) => <tr key={user.id}><td>{index + 1}</td><td><div className="users-person"><i>{initial(user.full_name)}</i><b>{user.full_name}</b></div></td><td>{user.email}</td><td><span className={`users-role ${user.role}`}>{user.role === "admin" ? "Admin" : "Client"}</span></td><td>{new Date(user.created_at).toLocaleDateString("id-ID", { day: "2-digit", month: "short", year: "numeric" })}</td><td><div className="users-actions"><button aria-label={`Lihat ${user.full_name}`} onClick={() => openModal("view", user)}><Eye size={17}/></button><button aria-label={`Ubah ${user.full_name}`} onClick={() => openModal("edit", user)}><Pencil size={17}/></button><button className="danger" aria-label={`Hapus ${user.full_name}`} onClick={() => openModal("delete", user)} disabled={Number(user.id) === Number(currentUser.id)}><Trash2 size={17}/></button></div></td></tr>) : <tr><td colSpan="6" className="users-empty">Belum ada pengguna.</td></tr>}</tbody></table></div></section></section></main>
    {modal && <div className="users-modal-backdrop" role="presentation" onMouseDown={closeModal}><section className="users-modal" role="dialog" aria-modal="true" aria-labelledby="users-modal-title" onMouseDown={(event) => event.stopPropagation()}><button className="users-modal-close" onClick={closeModal} aria-label="Tutup"><X size={19}/></button>{modal.type === "delete" ? <><h2 id="users-modal-title">Hapus pengguna?</h2><p>Pengguna <b>{selected.full_name}</b> akan dihapus permanen dari sistem.</p><div className="users-modal-actions"><button className="users-secondary" onClick={closeModal}>Batal</button><button className="users-delete" onClick={remove} disabled={saving}>{saving ? "Menghapus..." : "Hapus pengguna"}</button></div></> : modal.type === "view" ? <><h2 id="users-modal-title">Profil pengguna</h2><div className="users-profile-detail"><i>{initial(selected.full_name)}</i><div><b>{selected.full_name}</b><span>{selected.email}</span><em className={`users-role ${selected.role}`}>{selected.role === "admin" ? "Admin" : "Client"}</em></div></div><div className="users-modal-actions"><button className="users-secondary" onClick={closeModal}>Tutup</button><button className="users-primary" onClick={() => openModal("edit", selected)}>Ubah pengguna</button></div></> : <form onSubmit={save}><h2 id="users-modal-title">{modal.type === "edit" ? "Ubah pengguna" : "Tambah pengguna"}</h2><p>Lengkapi informasi akun pengguna di bawah ini.</p><label>Nama lengkap<input required minLength="3" value={form.full_name} onChange={(event) => setForm({ ...form, full_name: event.target.value })}/></label><label>Email<input required type="email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })}/></label><label>Password {modal.type === "edit" && <small>(kosongkan bila tidak diubah)</small>}<input required={modal.type === "create"} minLength="8" type="password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })}/></label><label>Role<select value={form.role} onChange={(event) => setForm({ ...form, role: event.target.value })}><option value="user">Client</option><option value="admin">Admin</option></select></label><div className="users-modal-actions"><button type="button" className="users-secondary" onClick={closeModal}>Batal</button><button className="users-primary" disabled={saving}>{saving ? "Menyimpan..." : "Simpan pengguna"}</button></div></form>}</section></div>}
  </div>;
}
