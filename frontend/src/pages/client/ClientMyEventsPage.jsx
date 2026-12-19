import { useState } from "react";
import { Link } from "react-router-dom";
import { CalendarCheck } from "lucide-react";
import { EmptyState, EventModal, EventRow } from "./ClientEventUI.jsx";
import { useClientEvents } from "./ClientEventsContext.jsx";

export default function ClientMyEventsPage() {
  const { myEvents, loading, error, reload, recommendProducts } = useClientEvents();
  const [selected, setSelected] = useState(null);
  const registeredEvents = myEvents.map((item) => ({ ...item, name: item.event_name, status: item.event_status }));
  return (
    <section className="client-section client-section-first">
      <div className="client-section-head">
        <div>
          <h1>Event Saya</h1>
          <p>Daftar event yang Anda ikuti.</p>
        </div>
      </div>
      {error && <div className="client-alert" role="alert"><span>{error}</span><button type="button" className="client-btn client-btn-outline" onClick={reload}>Coba Lagi</button></div>}
      {loading ? <div className="client-event-card client-skeleton" aria-label="Memuat event" /> : registeredEvents.length ? (
        <ul className="client-event-list">{registeredEvents.map((event) => <EventRow key={event.id} event={event} onDetail={setSelected} />)}</ul>
      ) : (
        <EmptyState icon={CalendarCheck} heading="h2" title="Anda belum mengikuti event apa pun." description="Daftar event yang dipublikasikan untuk melihatnya di sini." action={<Link to="/client/events" className="client-btn client-btn-gold">Jelajahi Event</Link>} />
      )}
      <EventModal event={selected} onClose={() => setSelected(null)} onRecommend={recommendProducts} isRegistered={myEvents.some((item) => String(item.event_id) === String(selected?.id))} />
    </section>
  );
}
