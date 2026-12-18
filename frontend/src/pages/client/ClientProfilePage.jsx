import { useOutletContext } from "react-router-dom";

export default function ClientProfilePage() {
  const { user, fullName, initials } = useOutletContext();
  const email = user.email || "-";

  return (
    <section className="client-section client-section-first">
      <div className="client-section-head">
        <div>
          <h1>Profil Saya</h1>
          <p>Informasi akun client JAVARA Anda.</p>
        </div>
      </div>
      <div className="client-profile-card">
        <span className="client-avatar client-avatar-lg">{initials}</span>
        <div className="client-profile-info">
          <h2>{fullName}</h2>
          <p>{email}</p>
          <span className="client-badge-client">Client</span>
        </div>
      </div>
      <div className="client-profile-actions">
        {/* TODO: aktifkan setelah endpoint update profil dan ubah password client tersedia */}
        <button type="button" className="client-btn client-btn-outline" disabled title="Segera hadir">
          Ubah Profil <span className="client-soon">Segera Hadir</span>
        </button>
        <button type="button" className="client-btn client-btn-outline" disabled title="Segera hadir">
          Ubah Password <span className="client-soon">Segera Hadir</span>
        </button>
      </div>
    </section>
  );
}
