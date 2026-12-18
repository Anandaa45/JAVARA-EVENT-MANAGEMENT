import { Link } from "react-router-dom";
import { CalendarCheck } from "lucide-react";
import { EmptyState } from "./ClientEventUI.jsx";

export default function ClientMyEventsPage() {
  return (
    <section className="client-section client-section-first">
      <div className="client-section-head">
        <div>
          <h1>Event Saya</h1>
          <p>Daftar event yang Anda ikuti.</p>
        </div>
      </div>
      {/* ponytail: registrations hardcoded empty; wire to participant endpoint when available */}
      <EmptyState
        icon={CalendarCheck}
        heading="h2"
        title="Anda belum mengikuti event apa pun."
        description="Event yang Anda daftarkan nantinya akan muncul di halaman ini."
        action={
          <Link to="/client/events" className="client-btn client-btn-gold">
            Jelajahi Event
          </Link>
        }
      />
    </section>
  );
}
