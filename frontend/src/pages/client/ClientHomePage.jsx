import { useState } from "react";
import { Link, useOutletContext } from "react-router-dom";
import { CalendarDays, Compass, Leaf } from "lucide-react";
import { useClientEvents } from "./ClientEventsContext.jsx";
import { EmptyState, EventCard, EventModal, EventRow, isUpcoming } from "./ClientEventUI.jsx";

export default function ClientHomePage() {
  const { fullName } = useOutletContext();
  const firstName = fullName.split(" ")[0];
  const { events, myEvents, loading, error, reload, registerEvent, recommendProducts } = useClientEvents();
  const [selected, setSelected] = useState(null);

  const featuredEvents = events.slice(0, 3);
  const upcomingEvents = events
    .filter(isUpcoming)
    .sort((a, b) => new Date(a.event_date) - new Date(b.event_date))
    .slice(0, 3);

  return (
    <>
      <section className="client-hero">
        <div>
          <p className="client-eyebrow">CLIENT PORTAL</p>
          <h1>Halo, {firstName}!</h1>
          <p className="client-hero-text">
            Temukan event JAVARA pilihan Anda, simpan rencana, dan ikuti pengalaman budaya yang berkesan.
          </p>
          <Link to="/client/events" className="client-btn client-btn-gold">
            Jelajahi Event
          </Link>
        </div>
        <span className="client-hero-deco" aria-hidden="true">
          <Leaf size={64} />
        </span>
      </section>

      {error && (
        <div className="client-alert" role="alert">
          <span>{error}</span>
          <button type="button" className="client-btn client-btn-outline" onClick={reload}>
            Coba Lagi
          </button>
        </div>
      )}

      <section className="client-section">
        <div className="client-section-head">
          <div>
            <h2>Event Pilihan</h2>
            <p>Event yang sedang dibuka untuk pendaftaran.</p>
          </div>
          <Link to="/client/events" className="client-link-btn">
            Lihat Semua
          </Link>
        </div>
        {loading ? (
          <div className="client-grid" aria-label="Memuat event">
            {[0, 1, 2].map((key) => (
              <div className="client-event-card client-skeleton" key={key} />
            ))}
          </div>
        ) : featuredEvents.length ? (
          <div className="client-grid">
            {featuredEvents.map((event) => (
              <EventCard key={event.id} event={event} onDetail={setSelected} />
            ))}
          </div>
        ) : (
          <EmptyState
            icon={CalendarDays}
            title="Belum ada event pilihan"
            description="Event yang dipublikasikan akan tampil di bagian ini."
          />
        )}
      </section>

      <section className="client-section">
        <div className="client-section-head">
          <div>
            <h2>Event Terdekat</h2>
            <p>Agenda terdekat yang akan berlangsung.</p>
          </div>
        </div>
        {loading ? (
          <div className="client-event-card client-skeleton" />
        ) : upcomingEvents.length ? (
          <ul className="client-event-list">
            {upcomingEvents.map((event) => (
              <EventRow key={event.id} event={event} onDetail={setSelected} />
            ))}
          </ul>
        ) : (
          <EmptyState
            icon={Compass}
            title="Belum ada event terdekat"
            description="Nantikan agenda JAVARA berikutnya. Anda dapat menjelajahi semua event kapan saja."
            action={
              <Link to="/client/events" className="client-btn client-btn-outline">
                Jelajahi Event
              </Link>
            }
          />
        )}
      </section>

      <EventModal event={selected} onClose={() => setSelected(null)} onRegister={registerEvent} onRecommend={recommendProducts} isRegistered={myEvents.some((item) => String(item.event_id) === String(selected?.id))} />
    </>
  );
}
