import { useMemo, useState } from "react";
import { Search, X } from "lucide-react";
import { useClientEvents } from "./ClientEventsContext.jsx";
import { EmptyState, EventCard, EventModal } from "./ClientEventUI.jsx";

export default function ClientEventsPage() {
  const { events, myEvents, loading, error, reload, registerEvent, recommendProducts } = useClientEvents();
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);

  const filteredEvents = useMemo(() => {
    const keyword = search.trim().toLowerCase();
    return events.filter(
      (event) =>
        !keyword ||
        (event.name || "").toLowerCase().includes(keyword) ||
        (event.location || "").toLowerCase().includes(keyword)
    );
  }, [events, search]);

  return (
    <section className="client-section client-section-first">
      <div className="client-section-head">
        <div>
          <h1>Jelajahi Event</h1>
          <p>Temukan event berdasarkan nama atau lokasi.</p>
        </div>
      </div>

      <div className="client-toolbar">
        <label className="client-search">
          <Search size={16} aria-hidden="true" />
          <span className="client-sr-only">Cari event</span>
          <input
            type="search"
            placeholder="Cari event atau lokasi..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          {search && (
            <button
              type="button"
              className="client-search-clear"
              aria-label="Hapus pencarian"
              onClick={() => setSearch("")}
            >
              <X size={15} aria-hidden="true" />
            </button>
          )}
        </label>
      </div>

      {loading ? (
        <div className="client-grid">
          {[0, 1, 2, 3].map((key) => (
            <div className="client-event-card client-skeleton" key={key} />
          ))}
        </div>
      ) : error ? (
        <div className="client-alert" role="alert">
          <span>{error}</span>
          <button type="button" className="client-btn client-btn-outline" onClick={reload}>
            Coba Lagi
          </button>
        </div>
      ) : filteredEvents.length ? (
        <div className="client-grid">
          {filteredEvents.map((event) => (
            <EventCard key={event.id} event={event} heading="h2" onDetail={setSelected} />
          ))}
        </div>
      ) : (
        <EmptyState
          icon={Search}
          heading="h2"
          title="Event tidak ditemukan"
          description="Coba kata kunci lain atau periksa ejaan nama dan lokasi event."
        />
      )}

      <EventModal event={selected} onClose={() => setSelected(null)} onRegister={registerEvent} onRecommend={recommendProducts} isRegistered={myEvents.some((item) => String(item.event_id) === String(selected?.id))} />
    </section>
  );
}
